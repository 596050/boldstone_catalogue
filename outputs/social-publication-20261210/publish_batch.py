"""Publish only this batch's 25 authorised deliveries, one job at a time.

Every Post is preceded by a durable intent. An uncertain submission is only ever
reconciled by reading the native platform; it is never clicked again.
"""
import json
import time

from batch_chrome import CONFIG, ORDER, OUT, PUBDIR, STATE, BatchChrome, reserved_blanks
from common import Hold, atomic_json, read_json, utc
from engine import Engine
from journal import Store
from settings import Settings
from workflow import Workflow

settings = Settings(CONFIG)
authorization = read_json(OUT / 'authorization.json')
assert authorization['publications'] == 25
assert read_json(OUT / 'live-duplicate-summary.json')['clean'], 'Live duplicate check has not passed'

manifest_path = OUT / 'manifest.json'
manifest = read_json(manifest_path)
if manifest['publish_authorized'] is not True:
    manifest['publish_authorized'] = True  # authorised by the owner for this exact batch (authorization.json)
    atomic_json(manifest_path, manifest)
jobs = settings.jobs(manifest_path)
assert len(jobs) == 25 and {j['post_key'] for j in jobs} == set(authorization['post_keys'])
by_key = {(j['payload']['post_key'], j['payload']['profile_id']): j for j in jobs}
order = [by_key[(post['post_key'], profile)]['id'] for post in manifest['posts'] for profile in ORDER]

log = (OUT / 'publication-run.log').open('a', encoding='utf-8')
retained = read_json(OUT / 'retained-composers.json') if (OUT / 'retained-composers.json').exists() else []


def say(*parts):
    line = ' '.join(str(p) for p in parts)
    print(line, flush=True)
    log.write(utc() + ' ' + line + '\n')
    log.flush()


def spare(chrome):
    used = {(b['window_id'], b['tab_id']) for b in chrome.bindings.values()}
    retired = {(r['old']['window_id'], r['old']['tab_id']) for r in retained}
    inventory = chrome.inventory()
    open_tabs = {(w['window_id'], t['tab_id']): (t['url'], w['active_tab_id'] == t['tab_id']) for w in inventory['windows'] for t in w['tabs']}
    for tab in reserved_blanks():
        key = (tab['window_id'], tab['tab_id'])
        url, active = open_tabs.get(key, (None, True))
        if key not in used and key not in retired and url == 'about:blank' and not active:
            return tab
    raise Hold('NO_RESERVED_BLANK_AVAILABLE', 'Reserve more background tabs')


def tab_ready(store, chrome, job):
    """A composer still holding an earlier job must not be reused before that job is verified."""
    name = job['payload']['profile_id']
    binding = chrome.bindings.get(name)
    if not binding or not binding.get('dirty') or binding.get('job_id') in (None, job['id']):
        return True, None
    previous = store.get(binding['job_id'])
    if previous['state'] != 'PUBLISHED':
        return False, 'waiting for ' + previous['payload']['title'] + ' to verify'
    if name != 'boldstone_threads':
        return False, 'composer still dirty after a verified post; inspect'
    new = spare(chrome)
    old = dict(binding)
    chrome.bind(name, new['window_id'], new['tab_id'], reserved_blank=True)
    retained.append({'utc': utc(), 'old': old, 'new': new, 'reason': 'Exact previous thread already verified; composer retained'})
    atomic_json(OUT / 'retained-composers.json', retained)
    say('Rebound boldstone_threads', old['tab_id'], '->', new['tab_id'])
    return True, None


def label(job):
    return job['payload']['profile_id'] + ' | ' + job['payload']['title']


with Store(STATE) as store:
    inserted = store.enqueue(jobs)
    store.export()
    store.backup()
    say('Enqueued', inserted, 'new deliveries;', len(jobs) - inserted, 'already recorded')
    for number in range(1, 81):
        attention = []
        for job_id in order:
            job = store.get(job_id)
            if job['state'] == 'PUBLISHED':
                continue
            if job['state'] == 'BLOCKED':
                attention.append(label(job) + ' BLOCKED ' + (job['last_error'] or ''))
                continue
            intent = store.has_intent(job_id)
            if job['next_attempt'] > time.time() or (intent and job['verify_attempts'] >= settings.policy['max_reconcile_attempts']):
                continue
            chrome = BatchChrome(settings, PUBDIR)
            try:
                if not intent:
                    ready, why = tab_ready(store, chrome, job)
                    if not ready:
                        attention.append(label(job) + ' ' + why)
                        continue
                say('Pass', number, 'Checking', label(job), job['state'])
                Engine(store, Workflow(settings, chrome, PUBDIR), settings.policy).run(job_id=job_id)
            except Exception as error:  # Engine records state; this only keeps the batch moving
                say('Error', label(job), getattr(error, 'code', type(error).__name__), str(error)[:400])
            finally:
                chrome.close()
            job = store.get(job_id)
            say('Result', label(job), job['state'], (job['last_error'] or '')[:400])
        rows = [store.get(j) for j in order]
        atomic_json(OUT / 'publication-progress.json', {'utc': utc(), 'pass': number, 'attention': attention,
                    'rows': [{'id': r['id'], 'title': r['payload']['title'], 'profile': r['payload']['profile_id'],
                              'state': r['state'], 'last_error': r['last_error']} for r in rows]})
        states = [r['state'] for r in rows]
        if all(s == 'PUBLISHED' for s in states):
            say('All 25 deliveries verified')
            break
        runnable = [r for r in rows if r['state'] != 'PUBLISHED' and r['state'] != 'BLOCKED' and not
                    (store.has_intent(r['id']) and r['verify_attempts'] >= settings.policy['max_reconcile_attempts'])]
        if not runnable:
            say('Stopping: remaining deliveries need attention:', json.dumps(attention))
            break
        wait = min(max(5, min(r['next_attempt'] for r in runnable) - time.time()), 60)
        time.sleep(wait)
    store.export()
    store.backup()
    results = []
    for job_id in order:
        job = store.get(job_id)
        results.append({'id': job_id, 'post_key': job['post_key'], 'title': job['payload']['title'],
                        'profile': job['payload']['profile_id'], 'state': job['state'], 'last_error': job['last_error'],
                        'attempts': job['attempts'], 'verify_attempts': job['verify_attempts'],
                        'has_intent': store.has_intent(job_id), 'receipt': job['receipt']})
    atomic_json(OUT / 'publication-results.json', {'utc': utc(), 'rows': results,
                                                   'confirmed': sum(r['state'] == 'PUBLISHED' for r in results)})
    say('Confirmed', sum(r['state'] == 'PUBLISHED' for r in results), 'of', len(results))
