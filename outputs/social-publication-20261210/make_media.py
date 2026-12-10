"""Make square sRGB JPEG deliveries with the complete sculpture visible.

No EXIF, GPS or camera metadata is copied. Originals are never modified.
"""
from datetime import datetime, timezone
from pathlib import Path
import hashlib, io, json
from PIL import Image, ImageChops, ImageCms, ImageOps, ImageStat

OUT = Path(__file__).resolve().parent
MEDIA = OUT / 'media'
MOUNT = (243, 242, 237)  # Same neutral mount as the 8 December batch.
LIMIT = 5_000_000
SRGB = ImageCms.createProfile('sRGB')

# square: already square; crop: square source rectangle; mount: complete photo on a square mount.
PLAN = {
    'BSI-123AABD474C1': ('mount', 2048, 'Complete portrait image on a neutral square mount'),
    'BSI-1B20DCA291BB': ('crop', 2048, 'Square framing with the complete disc visible'),
    'BSI-A76B86DA7928': ('square', 2048, None),
    'BSI-DB7FBD3E1323': ('square', 2048, None),
    'BSI-3C849B547D50': ('mount', 1600, 'Complete portrait image on a neutral square mount'),
}
CROP_CENTRE = {'BSI-1B20DCA291BB': (2778, 2142)}  # Disc centre in the upright original.


def sha(data):
    return hashlib.sha256(data).hexdigest()


def upright_srgb(path):
    with Image.open(path) as im:
        im.load()
        icc = im.info.get('icc_profile')
        if im.mode == 'RGBA':
            assert im.getchannel('A').getextrema() == (255, 255), 'Transparent pixels need a decision'
        im = ImageOps.exif_transpose(im).convert('RGB')
        if icc:
            src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            im = ImageCms.profileToProfile(im, src, SRGB, renderingIntent=ImageCms.Intent.PERCEPTUAL, outputMode='RGB')
        return im, (ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(icc))).strip() if icc else 'none (sRGB assumed)')


def frame(cid, im):
    kind, size, _ = PLAN[cid]
    record = {}
    if kind == 'square':
        assert im.width == im.height
        out = im if im.width == size else im.resize((size, size), Image.LANCZOS)
    elif kind == 'crop':
        side = min(im.size)
        cx, cy = CROP_CENTRE[cid]
        left, top = cx - side // 2, cy - side // 2
        box = (left, top, left + side, top + side)
        assert box[0] >= 0 and box[1] >= 0 and box[2] <= im.width and box[3] <= im.height, box
        out = im.crop(box).resize((size, size), Image.LANCZOS)
        record['source_rectangle'] = list(box)
    else:
        margin = round(size * 44 / 2048)
        scale = min((size - 2 * margin) / im.width, (size - 2 * margin) / im.height, 1.0)
        w, h = round(im.width * scale), round(im.height * scale)
        photo = im if (w, h) == im.size else im.resize((w, h), Image.LANCZOS)
        out = Image.new('RGB', (size, size), MOUNT)
        x, y = (size - w) // 2, (size - h) // 2
        out.paste(photo, (x, y))
        record['photo_rectangle'] = [x, y, x + w, y + h]
    return out, record


def web_difference(original, cid):
    """Mean absolute difference (0-1) against the shop's primary image, after matching sizes."""
    web_path = OUT / 'shop/primary' / (cid + '.jpg')
    with Image.open(web_path) as web:
        web = ImageOps.exif_transpose(web).convert('RGB')
        ours = original.resize(web.size, Image.LANCZOS)
        diff = ImageChops.difference(ours, web)
        return round(sum(ImageStat.Stat(diff).mean) / 3 / 255, 3)


receipts = {r['catalogue_id']: r for r in json.loads((OUT / 'download-receipts.json').read_text())}
results = []
for cid, (kind, size, framing) in PLAN.items():
    receipt = receipts[cid]
    original_path = Path(receipt['original_media_path'])
    assert sha(original_path.read_bytes()) == receipt['sha256'], 'Original changed since download'
    im, colour = upright_srgb(original_path)
    out, record = frame(cid, im)
    buffer = io.BytesIO()
    out.save(buffer, 'JPEG', quality=93, subsampling=0, optimize=True)  # no exif= / icc_profile= arguments
    data = buffer.getvalue()
    assert len(data) < LIMIT, (cid, len(data))
    delivery = MEDIA / (cid + '.jpg')
    if delivery.exists():
        assert sha(delivery.read_bytes()) == sha(data), 'A different delivery file already exists; inspect it first'
    else:
        delivery.write_bytes(data)
    with Image.open(delivery) as check:
        check.verify()
    with Image.open(delivery) as check:
        assert check.size == (size, size) and not check.getexif() and 'icc_profile' not in check.info
    results.append({
        'catalogue_id': cid, 'title': receipt['title'], 'dropbox_id': receipt['dropbox_id'], 'name': receipt['name'],
        'dropbox_path': receipt['dropbox_path'], 'bytes': receipt['bytes'], 'sha256': receipt['sha256'],
        'dropbox_hash': receipt['dropbox_hash'], 'original_dimensions': receipt['dimensions'],
        'source_colour_profile': colour, 'primary_image_pixel_difference': web_difference(im, cid),
        'mime': 'image/jpeg', 'publication_path': str(delivery), 'publication_bytes': len(data),
        'publication_sha256': sha(data), 'publication_dimensions': [size, size],
        'metadata_copied': False, **({'framing': framing} if framing else {}), **record,
        'utc': datetime.now(timezone.utc).isoformat(),
    })
(OUT / 'media-verification.json').write_text(json.dumps(results, ensure_ascii=False, indent=2) + '\n')
for r in results:
    print(r['catalogue_id'], r['publication_dimensions'], r['publication_bytes'], 'web-diff', r['primary_image_pixel_difference'], r.get('framing', 'square original'), r.get('source_rectangle') or r.get('photo_rectangle') or '')
