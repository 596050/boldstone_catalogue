"""Rank unposted catalogue sculptures that are live in the shop. Read-only."""
from pathlib import Path
import json, re, sqlite3, unicodedata

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def norm(text):
    text = unicodedata.normalize('NFKC', text or '').lower().replace('’', "'")
    return re.sub(r'\s+', ' ', text).strip()


def base_design(title):
    """'Lunar Phase IV - Silver Finish' -> 'lunar phase iv'."""
    return norm(title.split(' - ')[0])


snapshot = json.loads((OUT / 'candidate-snapshot.json').read_text())
shop = []
for page in sorted((OUT / 'shop').glob('buy-page-*.json')):
    shop += json.loads(page.read_text())['items']
shop_by_title = {}
for item in shop:
    shop_by_title.setdefault(norm(item['title']), []).append(item)

# Everything the publisher has ever queued, published or imported as history.
db = sqlite3.connect((ROOT / 'social-publisher/state/outbox.sqlite3').as_uri() + '?mode=ro', uri=True)
posted_keys, posted_titles, corpus = set(), set(), []
for post_key, payload in db.execute('SELECT post_key, payload FROM jobs'):
    p = json.loads(payload)
    posted_keys.add(post_key)
    if p.get('catalogue_id'):
        posted_keys.add(p['catalogue_id'])
    posted_titles.add(norm(p.get('title')))
    corpus.append(norm(p.get('title')) + '\n' + norm(p.get('caption')))

# Every earlier batch manifest, including draft-only and unauthorized ones.
manifests = []
for path in sorted((ROOT / 'outputs').glob('*/*.json')):
    if path.parent == OUT or path.stat().st_size > 3_000_000:
        continue
    try:
        data = json.loads(path.read_text())
    except (ValueError, UnicodeDecodeError):
        continue
    if isinstance(data, dict) and 'batch_id' in data and isinstance(data.get('posts'), list):
        manifests.append(str(path.relative_to(ROOT)))
        for post in data['posts']:
            for key in ('post_key', 'catalogue_id'):
                if post.get(key):
                    posted_keys.add(post[key])
            posted_titles.add(norm(post.get('title')))
            for target in (post.get('targets') or {}).values():
                corpus.append(norm(target.get('caption')))
            for caption in (post.get('captions') or {}).values():
                corpus.append(norm(caption))
posted_bases = {base_design(t) for t in posted_titles if t}
blob = '\n'.join(corpus)

rows = []
for product in snapshot['products']:
    pid, title = product['catalogue_id'], product['title']
    matches = shop_by_title.get(norm(title), [])
    item = matches[0] if len(matches) == 1 else None
    variant = (item or {}).get('variants', [{}])[0] if item else {}
    base = base_design(title)
    flags = {
        'key_posted': pid in posted_keys,
        'title_posted': norm(title) in posted_titles or norm(title) in blob,
        'design_posted_other_finish': base in posted_bases or bool(re.search(r'\b' + re.escape(base) + r'\b', blob)),
        'shop_matches': len(matches),
    }
    photo = product['photo']
    rows.append({
        'catalogue_id': pid, 'title': title, 'family': product['fields'].get('Family'),
        'sku': product['sku'], 'catalogue_price_gbp': product['price_gbp'],
        'shop_url': 'https://boldstonesculpture.com' + item['fullUrl'] if item else None,
        'shop_price_gbp': float(variant['priceMoney']['value']) if item else None,
        'shop_sku': variant.get('sku'), 'shop_variant_id': variant.get('id'),
        'shop_unlimited': variant.get('unlimited'), 'shop_qty': variant.get('qtyInStock'),
        'shop_visible': item.get('workflowState') == 1 if item else None,
        'photo_id': photo['id'], 'photo_name': photo['name'],
        'photo_dimensions': photo['original'].get('dimensions'), 'photo_bytes': photo['original'].get('bytes'),
        'availability': product['fields'].get('Availability'),
        'dimensions': product['fields'].get('Dimensions / depth'),
        'material': product['fields'].get('Material / finish'),
        **flags,
    })

fresh = [r for r in rows if r['shop_url'] and not (r['key_posted'] or r['title_posted'])]
new_design = [r for r in fresh if not r['design_posted_other_finish']]
summary = {
    'catalogue_candidates': len(rows), 'live_in_shop': sum(1 for r in rows if r['shop_url']),
    'not_posted': len(fresh), 'new_designs': len(new_design),
    'price_mismatches': [r['catalogue_id'] for r in fresh if r['shop_price_gbp'] != r['catalogue_price_gbp']],
    'scanned_manifests': len(manifests), 'outbox_jobs': len(corpus) - sum(1 for _ in ()),
}
(OUT / 'candidate-ranking.json').write_text(json.dumps(
    {'summary': summary, 'manifests': manifests, 'new_designs': new_design,
     'finish_variants_of_posted_designs': [r for r in fresh if r['design_posted_other_finish']]},
    ensure_ascii=False, indent=2) + '\n')
print(json.dumps(summary, ensure_ascii=False))
for r in sorted(new_design, key=lambda r: (r['family'] or '', r['title'])):
    print(f"{r['catalogue_id']}  £{r['shop_price_gbp']:>7.2f}  {r['title'][:52]:52s} {str(r['photo_dimensions']):12s} {r['photo_name'][:58]}")
