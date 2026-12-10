"""Bind reserved background tabs and check each platform's live recent posts. Never posts."""
import json
import re
import time

from batch_chrome import BINDINGS, CONFIG, OUT, PUBDIR, BatchChrome, reserved_blanks
from common import Hold, atomic_json, utc
from settings import Settings

settings = Settings(CONFIG)
chrome = BatchChrome(settings, PUBDIR)
posts = json.loads((OUT / 'posts.json').read_text())['posts']
titles = [p['title'] for p in posts]
names = {p['title']: re.split(r' - | Relief$', p['title'])[0].strip() for p in posts}

# 1. Bind each profile to its own confirmed blank, still open and in the background.
inventory = chrome.inventory()
open_tabs = {(w['window_id'], t['tab_id']): t['url'] for w in inventory['windows'] for t in w['tabs']}
blanks = [t for t in reserved_blanks() if open_tabs.get((t['window_id'], t['tab_id'])) == 'about:blank']
used = {(b['window_id'], b['tab_id']) for b in chrome.bindings.values()}
for name in BINDINGS:
    if name in chrome.bindings and open_tabs.get((chrome.bindings[name]['window_id'], chrome.bindings[name]['tab_id'])):
        continue
    tab = next(t for t in blanks if (t['window_id'], t['tab_id']) not in used)
    chrome.bind(name, tab['window_id'], tab['tab_id'], reserved_blank=True)
    used.add((tab['window_id'], tab['tab_id']))
spares = [t for t in blanks if (t['window_id'], t['tab_id']) not in used]
atomic_json(OUT / 'tab-plan.json', {'utc': utc(), 'bindings': {k: {x: chrome.bindings[k][x] for x in ('window_id', 'tab_id')} for k in BINDINGS},
                                    'spares': spares})
print(json.dumps({'bound': {k: chrome.bindings[k]['tab_id'] for k in BINDINGS}, 'spares': [t['tab_id'] for t in spares]}), flush=True)


def settle(name, marker=None, timeout=25):
    """Snapshot until the page text stops growing (and shows the marker, if given)."""
    deadline, last = time.monotonic() + timeout, -1
    while True:
        snap = chrome.call(name, {'op': 'snapshot', 'fullDocument': True})
        size = len(snap['text'])
        if size == last and size > 400 and (marker is None or marker in snap['text']):
            return snap
        if time.monotonic() > deadline:
            return snap
        last = size
        time.sleep(1.5)


# 2. Recent posts on every destination must not already mention these sculptures.
reads = {
    'boldstone_google_business_profile': (settings.profile('boldstone_google_business_profile')['inventory_url'], 'Your posts'),
    'sally_linkedin': ('https://www.linkedin.com/in/sally-price-1193858a/recent-activity/all/', 'All activity'),
    'boldstone_threads': (settings.profile('boldstone_threads')['inventory_url'], 'boldstonesculpture'),
    'boldstone_instagram': (settings.profile('boldstone_instagram')['profile_url'], 'boldstonesculpture'),
    'boldstone_facebook': (settings.profile('boldstone_facebook')['inventory_url'], None),
}
found = {}
for name, (url, marker) in reads.items():
    chrome.navigate(name, url)
    snap = settle(name, marker)
    short = name.replace('boldstone_', '').replace('sally_', '').replace('_business_profile', '')
    atomic_json(OUT / (short + '-inventory.json'), {'utc': utc(), 'url': snap['url'], 'title': snap['title'],
                                                     'text': snap['text'], 'links': snap['links']})
    text = snap['text'].lower()
    hits = [t for t in titles if t.lower() in text or names[t].lower() in text]
    found[name] = hits
    print(json.dumps({'profile': name, 'url': snap['url'], 'chars': len(snap['text']), 'matches': hits}), flush=True)

# 3. Meta's Published search covers both Facebook and Instagram posts (Nov 30 / Dec 8 method).
search = [{'selector': 'input[type=text]', 'name': 'Search by ID or caption'}]
checks = []
for post in posts:
    chrome.call('boldstone_facebook', {'op': 'set_text', 'locator': search, 'value': ''})
    deadline = time.monotonic() + 45
    while not any(c['name'].startswith('Select item with ID ') for c in chrome.call('boldstone_facebook', {'op': 'snapshot', 'fullDocument': True})['controls']):
        if time.monotonic() > deadline:
            raise Hold('META_INVENTORY_NOT_SETTLED')
        time.sleep(0.5)
    chrome.call('boldstone_facebook', {'op': 'set_text', 'locator': search, 'value': post['title']})
    deadline = time.monotonic() + 45
    while True:
        snap = chrome.call('boldstone_facebook', {'op': 'snapshot', 'fullDocument': True})
        rows = [c for c in snap['controls'] if c['name'].startswith('Select item with ID ')]
        if 'No activity during this date range' in snap['text']:
            result = {'no_matches': True, 'matches': []}
            break
        if post['title'] in snap['text'] and rows:
            result = {'no_matches': False, 'matches': [c['name'] for c in rows]}
            break
        if time.monotonic() > deadline:
            raise Hold('META_SEARCH_NOT_SETTLED', post['title'])
        time.sleep(0.5)
    checks.append({'post_key': post['post_key'], 'title': post['title'], 'search': post['title'], **result,
                   'scope': 'Meta Published, native date range', 'utc': utc()})
    atomic_json(OUT / 'duplicate-checks.json', checks)
    print(json.dumps(checks[-1]), flush=True)
chrome.call('boldstone_facebook', {'op': 'set_text', 'locator': search, 'value': ''})
chrome.close()

clean = all(not v for v in found.values()) and all(c['no_matches'] for c in checks)
atomic_json(OUT / 'live-duplicate-summary.json', {'utc': utc(), 'inventory_matches': found, 'meta_search_clean': all(c['no_matches'] for c in checks), 'clean': clean})
print(json.dumps({'clean': clean}))
if not clean:
    raise SystemExit('Existing post found; inspect before publishing')
