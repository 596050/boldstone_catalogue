"""Write review.html for the prepared (unpublished) batch."""
from html import escape
from pathlib import Path
import json
from PIL import Image
from PIL.ExifTags import TAGS

OUT = Path(__file__).resolve().parent
posts = json.loads((OUT / 'posts.json').read_text())['posts']
media = {r['catalogue_id']: r for r in json.loads((OUT / 'media-verification.json').read_text())}
downloads = {r['catalogue_id']: r for r in json.loads((OUT / 'download-receipts.json').read_text())}
validation = json.loads((OUT / 'validation.json').read_text())


def provenance(path):
    with Image.open(path) as im:
        exif = im.getexif()
        sub = exif.get_ifd(0x8769)
        make = exif.get(271)
        model = exif.get(272)
        fmt = im.format
    if not make:
        return f'{fmt} with no camera metadata.'
    camera = f'{make} {model}'.strip()
    if 0x927c in sub:
        return f'{fmt} with full {camera} camera metadata, including maker data. The GPS location is not copied to the published image.'
    return (f'{fmt} carrying {camera} camera tags but no maker data. Cameras do not save {fmt} files like this; '
            'it matches the files produced by the aidefector tool. Needs your confirmation.')


def para(text):
    return '<p>' + escape(text).replace('\n', '<br>') + '</p>'


articles = []
for post in posts:
    cid = post['post_key']
    m, d = media[cid], downloads[cid]
    name, _, finish = post['title'].partition(' - ')
    c = post['captions']
    framing = m.get('framing', 'Square original image')
    articles.append(f'''<article><img alt="{escape(post['alt_text'])}" src="media/{cid}.jpg"><div>
<h2>{escape(name)}</h2><p><a href="{escape(post['website_url'])}">{escape(finish or 'Shop page')} · £{post['price_gbp']:.2f}</a></p>
<p class="note">{escape(framing)}. {escape(provenance(d['original_media_path']))}</p>
<details><summary>Read captions</summary><h4>Instagram and Facebook (with product tag: {escape(post['title'])}, £{post['price_gbp']:.2f})</h4>{para(c['boldstone_instagram'])}
<h4>Threads</h4>{para(c['boldstone_threads'])}<h4>LinkedIn</h4>{para(c['sally_linkedin'])}
<h4>Google Posts (Buy button to the shop page)</h4>{para(c['boldstone_google_business_profile'])}
<h4>Alt text</h4>{para(post['alt_text'])}</details></div></article>''')

html = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Boldstone Sculpture · Queued posts</title><style>
*{{box-sizing:border-box}}body{{max-width:960px;margin:auto;padding:48px 24px 64px;font:16px/1.55 system-ui,sans-serif;color:#292921;background:#faf9f6}}h1,h2{{font-family:Georgia,serif;font-weight:400;line-height:1.2}}h1{{font-size:clamp(2.4rem,6vw,4rem);margin:6px 0 14px}}header{{margin-bottom:36px}}header p{{margin:4px 0}}article{{display:grid;grid-template-columns:155px 1fr;gap:28px;padding:24px 0;border-top:1px solid #cfcbbf;align-items:center}}article img{{width:155px;height:145px;object-fit:contain;background:#f3f2ed}}h2{{font-size:1.55rem;margin:0}}article p{{margin:6px 0 12px}}.note{{font-size:.9rem;color:#5d5a4f;max-width:65ch}}details{{margin-top:14px}}summary{{width:fit-content;cursor:pointer;color:#304f45}}details h4{{margin:15px 0 0}}details p{{max-width:65ch}}a{{color:#304f45;text-underline-offset:.2em}}@media(max-width:530px){{body{{padding:24px 16px}}article{{grid-template-columns:82px 1fr;gap:14px;align-items:start}}article img{{width:82px;height:95px}}}}
</style><main><header><p>Boldstone Sculpture</p><h1>Queued posts</h1>
<p>10 December 2026 · {validation['deliveries']} posts prepared: five sculptures on Instagram, Facebook, Threads, LinkedIn and Google Posts. <strong>Nothing has been published.</strong></p>
<p>The manifest is frozen with publishing switched off until you approve it. None of these sculptures, titles or photos appear in any earlier post or manifest. The shop pages, prices and original photos were checked today. Previous batch: <a href="../social-publication-20261208/review.html">8 December, 25 posts</a>.</p></header>
{''.join(articles)}</main></html>
'''
(OUT / 'review.html').write_text(html)
print('review.html', len(html))
