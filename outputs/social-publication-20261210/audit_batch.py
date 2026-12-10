"""Independent audit of this batch's receipts, intents and evidence (read-only)."""
import json
from collections import Counter
from pathlib import Path

from batch_chrome import OUT, STATE
from common import atomic_json, digest, utc

NAMES = {'boldstone_instagram': 'Instagram', 'boldstone_facebook': 'Facebook', 'boldstone_threads': 'Threads',
         'sally_linkedin': 'LinkedIn', 'boldstone_google_business_profile': 'Google Posts'}
results = json.loads((OUT / 'publication-results.json').read_text())['rows']
ledger = [json.loads(line) for line in (STATE / 'intent-ledger.jsonl').read_text().splitlines() if line.strip()]
ids = {r['id'] for r in results}
intents = Counter(e['job']['id'] for e in ledger if e['kind'] == 'PUBLISH_INTENT' and e['job']['id'] in ids)
media = {m['catalogue_id']: m for m in json.loads((OUT / 'media-verification.json').read_text())}

published = [r for r in results if r['state'] == 'PUBLISHED']
problems = []
for r in published:
    receipt = r['receipt']
    evidence = Path(receipt['evidence_path'])
    if not evidence.is_file() or digest(evidence.read_bytes()) != receipt['evidence_sha256']:
        problems.append(r['id'] + ' evidence missing or changed')
    if not (receipt.get('caption_verified') and receipt.get('author_verified') and (receipt.get('photo_verified') or receipt.get('video_verified'))):
        problems.append(r['id'] + ' receipt incomplete')
    if receipt.get('media_sha256') and receipt['media_sha256'] != media[r['post_key']]['publication_sha256']:
        problems.append(r['id'] + ' photo hash differs')
story = 0
for r in published:
    if r['profile'] == 'boldstone_facebook':
        ready = OUT / 'publisher' / 'evidence' / (r['id'] + '-ready.json')
        if ready.is_file() and '{"image": false, "label": "Share to Facebook story", "text": "true"}' in json.dumps(json.loads(ready.read_text()), sort_keys=True):
            story += 1
links = [r['receipt']['native_url'] for r in published]
originals = sum(digest(Path(m['publication_path']).read_bytes()) == m['publication_sha256'] for m in media.values())
audit = {
    'utc': utc(),
    'verified': len(published),
    'counts': {NAMES[k]: sum(r['profile'] == k for r in published) for k in NAMES},
    'distinct_native_post_links': len(set(links)),
    'one_intent_per_verified_post': all(intents[r['id']] == 1 for r in published),
    'total_new_publish_intents': sum(intents.values()),
    'verified_commerce_tags': sum(bool(r['receipt'].get('product_tag_verified')) for r in published if r['profile'] in ('boldstone_facebook', 'boldstone_instagram')),
    'facebook_story_sharing_selected': story,
    'delivery_photos_unchanged': originals,
    'not_published': [{'title': r['title'], 'profile': r['profile'], 'state': r['state'], 'last_error': r['last_error']} for r in results if r['state'] != 'PUBLISHED'],
    'problems': problems,
    'review': str(OUT / 'review.html'),
}
atomic_json(OUT / 'audit.json', audit)
print(json.dumps(audit, ensure_ascii=False, indent=2))
