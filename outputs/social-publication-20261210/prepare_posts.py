"""Freeze the next five-sculpture batch as an UNAUTHORIZED manifest (publish_authorized=false).

Nothing here enqueues, opens a browser or publishes. Enqueue only after the owner
approves this exact batch: set publish_authorized to true, then validate/enqueue/run.
"""
from pathlib import Path
import json, sqlite3, sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT / 'social-publisher'))
from common import atomic_json, digest, utc
from settings import Settings

BATCH = 'five-new-sculptures-20261210'
ORDER = ['boldstone_google_business_profile', 'sally_linkedin', 'boldstone_threads', 'boldstone_facebook', 'boldstone_instagram']
copy = json.loads((OUT / 'copy.json').read_text())
snapshot = {p['catalogue_id']: p for p in json.loads((OUT / 'candidate-snapshot.json').read_text())['products']}
ranking = {r['catalogue_id']: r for r in json.loads((OUT / 'candidate-ranking.json').read_text())['new_designs']}
media = {r['catalogue_id']: r for r in json.loads((OUT / 'media-verification.json').read_text())}
website = {r['catalogue_id']: r for r in json.loads((OUT / 'website-verification.json').read_text())}
downloads = {r['catalogue_id']: r for r in json.loads((OUT / 'download-receipts.json').read_text())}
manifests = json.loads((OUT / 'candidate-ranking.json').read_text())['manifests']
assert list(copy) == list(media) == list(website) and len(copy) == 5

db = sqlite3.connect((ROOT / 'social-publisher/state/outbox.sqlite3').as_uri() + '?mode=ro', uri=True)
ledger = (ROOT / 'social-publisher/state/intent-ledger.jsonl').read_text()
known_media = {row[0] for row in db.execute("SELECT json_extract(payload,'$.media_sha256') FROM jobs")}

posts, frozen, selected, history = [], [], [], []
for cid, text in copy.items():
    product, rank, m, page, dl = snapshot[cid], ranking[cid], media[cid], website[cid], downloads[cid]
    title, url, price = product['title'], rank['shop_url'], product['price_gbp']
    # Fresh, live, unchanged and never queued before.
    assert all(page['checks'].values()) and page['url'] == url and float(page['price']) == price == rank['shop_price_gbp']
    assert digest(Path(m['publication_path']).read_bytes()) == m['publication_sha256']
    assert digest(Path(dl['original_media_path']).read_bytes()) == dl['sha256'] == product['photo']['original']['sha256']
    assert not db.execute('SELECT 1 FROM jobs WHERE post_key=? OR json_extract(payload,"$.catalogue_id")=?', (cid, cid)).fetchone()
    title_hits = db.execute('SELECT post_key FROM jobs WHERE lower(json_extract(payload,"$.caption")) LIKE ? OR lower(json_extract(payload,"$.title")) LIKE ?',
                            ('%' + title.lower() + '%', '%' + title.lower() + '%')).fetchall()
    assert not title_hits, title_hits
    assert m['publication_sha256'] not in known_media and dl['sha256'] not in known_media
    intent_hits = [token for token in (cid, title) if token in ledger]
    assert not intent_hits, intent_hits

    head = title + '\n\n' + text['description']
    captions = {
        'boldstone_google_business_profile': head + '\n\n' + text['dimensions'] + '\n\nDesigned by Sally Price for Boldstone. Select Buy to see the individual sculpture and its specifications.',
        'sally_linkedin': head + '\n\n' + text['linkedin_extra'] + '\n\n' + text['dimensions'] + '\n\nSally Price for Boldstone Sculpture.\n' + url,
        'boldstone_threads': head + '\n\n' + url,
        'boldstone_facebook': head + '\n\n' + text['dimensions'] + '\n\n' + text['material'] + '\n\nView the sculpture through its product tag or on the studio website.\n' + url,
    }
    captions['boldstone_instagram'] = captions['boldstone_facebook']
    assert len(captions['boldstone_threads']) <= 500 and len(captions['boldstone_instagram']) < 2200 and len(captions['boldstone_google_business_profile']) < 1500
    tag = {'name': title, 'price_text': '£' + format(price, '.2f')}
    targets = {
        'boldstone_google_business_profile': {'caption': captions['boldstone_google_business_profile'], 'purchase_url': url, 'button_label': 'Buy'},
        'sally_linkedin': {'caption': captions['sally_linkedin'], 'purchase_url': url},
        'boldstone_threads': {'caption': captions['boldstone_threads'], 'purchase_url': url},
        'boldstone_facebook': {'caption': captions['boldstone_facebook'], 'purchase_url': url, 'product_tag': tag},
        'boldstone_instagram': {'caption': captions['boldstone_instagram'], 'purchase_url': url, 'product_tag': tag},
    }
    base = {'post_key': cid, 'catalogue_id': cid, 'sku': product['sku'], 'title': title,
            'media_path': m['publication_path'], 'sha256': m['publication_sha256'], 'alt_text': text['alt_text']}
    frozen.append({**base, 'targets': {k: targets[k] for k in ORDER}})
    posts.append({**base, 'website_url': url, 'price_gbp': price, 'captions': {k: captions[k] for k in ORDER}})
    selected.append({'catalogue_id': cid, 'title': title, 'sku': product['sku'], 'fields': product['fields'],
                     'surface_effect': product['surface_effect'], 'price_gbp': price, 'product': product['product'],
                     'coverage': product['coverage'], 'photo': product['photo'], 'website_url': url,
                     'commerce_variant_id': rank['shop_variant_id'], 'shop_sku': rank['shop_sku'],
                     'original_media_path': dl['original_media_path'], 'original_sha256': dl['sha256'],
                     'delivery_media_path': m['publication_path'], 'delivery_sha256': m['publication_sha256']})
    history.append({'catalogue_id': cid, 'title': title, 'exact_historical_matches': [], 'historical_finish_variant': False,
                    'scanned_manifests': len(manifests), 'outbox_and_media_checked': True, 'prior_intent_matches': []})

manifest = {'schema_version': 1, 'batch_id': BATCH, 'publish_authorized': False, 'posts': frozen}
path = OUT / 'manifest.json'
if path.exists():
    existing = json.loads(path.read_text())
    assert existing['posts'] == manifest['posts'] and existing['batch_id'] == BATCH, 'Refusing to change a frozen manifest'
else:
    atomic_json(path, manifest)

# Every guard the publisher's validate command applies, minus the authorization flag.
settings = Settings(OUT / 'config/profiles.json')
jobs = settings.jobs(path, require_authorized=False)
assert len(jobs) == 25
clashes = [j['id'] for j in jobs if db.execute('SELECT 1 FROM jobs WHERE id=?', (j['id'],)).fetchone()]
assert not clashes, clashes

atomic_json(OUT / 'posts.json', {'batch_id': BATCH, 'posts': posts})
atomic_json(OUT / 'selected-products.json', selected)
atomic_json(OUT / 'history-check.json', history)
atomic_json(OUT / 'validation.json', {'utc': utc(), 'manifest': str(path), 'manifest_sha256': digest(path.read_bytes()),
                                      'publish_authorized': False, 'deliveries': len(jobs),
                                      'per_profile': {k: sum(1 for j in jobs if j['payload']['profile_id'] == k) for k in ORDER},
                                      'outbox_id_clashes': clashes, 'config': str(OUT / 'config/profiles.json')})
print(json.dumps({'deliveries': len(jobs), 'publish_authorized': False,
                  'threads_lengths': [len(p['captions']['boldstone_threads']) for p in posts],
                  'instagram_lengths': [len(p['captions']['boldstone_instagram']) for p in posts],
                  'google_lengths': [len(p['captions']['boldstone_google_business_profile']) for p in posts]}))
