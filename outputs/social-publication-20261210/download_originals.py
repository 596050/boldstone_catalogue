"""Download each Dropbox original once (links on stdin, never stored) and verify it."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import hashlib, json, sys, urllib.request
from PIL import Image

OUT = Path(__file__).resolve().parent
media = OUT / 'media'
media.mkdir(exist_ok=True)
snapshot = {p['catalogue_id']: p for p in json.loads((OUT / 'candidate-snapshot.json').read_text())['products']}
by_file = {p['photo']['id']: p for p in snapshot.values()}
links = json.loads(sys.stdin.read())['entries']


def dropbox_hash(raw):
    blocks = b''.join(hashlib.sha256(raw[i:i + 4194304]).digest() for i in range(0, len(raw), 4194304))
    return hashlib.sha256(blocks).hexdigest()


def fetch(link):
    product = by_file[link['id']]
    original = product['photo']['original']
    ext = Path(link['name']).suffix.lower()
    path = media / (product['catalogue_id'] + '-original' + ext)
    assert not path.exists(), 'Inspect an existing source before downloading again: ' + str(path)
    with urllib.request.urlopen(link['download_url'], timeout=120) as response:
        raw = response.read()
    sha = hashlib.sha256(raw).hexdigest()
    checks = {
        'size_matches_link': len(raw) == link['size'],
        'size_matches_catalogue': len(raw) == original['bytes'],
        'dropbox_hash_matches_link': dropbox_hash(raw) == link['content_hash'],
        'dropbox_hash_matches_catalogue': dropbox_hash(raw) == original['dropbox_content_hash'],
        'sha256_matches_catalogue': sha == original['sha256'],
    }
    assert all(checks.values()), (product['catalogue_id'], checks)
    path.write_bytes(raw)
    with Image.open(path) as im:
        im.verify()
    with Image.open(path) as im:
        size = list(im.size)
        mode = im.mode
    assert size == original['dimensions'], (size, original['dimensions'])
    return {'catalogue_id': product['catalogue_id'], 'title': product['title'], 'dropbox_id': link['id'],
            'name': link['name'], 'dropbox_path': link['path_display'], 'bytes': len(raw), 'sha256': sha,
            'dropbox_hash': link['content_hash'], 'dimensions': size, 'mode': mode,
            'original_media_path': str(path), 'checks': checks,
            'utc': datetime.now(timezone.utc).isoformat()}


with ThreadPoolExecutor(max_workers=6) as pool:
    receipts = list(pool.map(fetch, links))
(OUT / 'download-receipts.json').write_text(json.dumps(receipts, ensure_ascii=False, indent=2) + '\n')
for r in receipts:
    print(r['catalogue_id'], r['title'], r['dimensions'], r['mode'], r['bytes'], 'all checks passed')
