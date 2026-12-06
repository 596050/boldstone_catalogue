"""Download each verified Dropbox original once and read current shop pages."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import csv, hashlib, json, sys, urllib.request
from PIL import Image, ImageOps, ImageDraw

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
rows=json.loads((OUT/'selected-products.json').read_text())
links={r['id']:r for r in json.loads(sys.argv[1])}
feed=list(csv.DictReader((ROOT/'outputs/retail-catalogue-channels-20261031/inventory-after-descriptions.csv').open()))
media=OUT/'media';media.mkdir(exist_ok=True)
def download(row):
    fid=row['photo']['id'];record=links[fid]
    matches=[r for r in feed if r['SKU']==row['sku'] and r['Title']==row['title']]
    assert len(matches)==1
    native=matches[0]
    row['website_url']='https://boldstonesculpture.com/buy/p/'+native['Product URL']
    row['commerce_variant_id']=native['Variant ID [Non Editable]']
    path=media/(row['catalogue_id']+'.png')
    assert not path.exists(), 'Inspect an existing source before downloading again'
    with urllib.request.urlopen(record['download_url'],timeout=60) as response:
        raw=response.read()
    sha=hashlib.sha256(raw).hexdigest()
    blocks=b''.join(hashlib.sha256(raw[i:i+4194304]).digest() for i in range(0,len(raw),4194304))
    content_hash=hashlib.sha256(blocks).hexdigest()
    assert len(raw)==record['size'] and content_hash==record['content_hash']
    assert sha==row['photo']['original']['sha256']
    path.write_bytes(raw)
    with Image.open(path) as im:
        im.verify()
    with Image.open(path) as im:
        dimensions=list(im.size)
    assert dimensions==row['photo']['original']['dimensions'] and len(raw)<5000000
    row.update(original_media_path=str(path),original_sha256=sha,delivery_media_path=str(path),delivery_sha256=sha)
    request=urllib.request.Request(row['website_url'],headers={'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(request,timeout=60) as response:
        assert response.status==200 and response.url==row['website_url']
        html=response.read()
    (OUT/(row['catalogue_id']+'-product.html')).write_bytes(html)
    receipt={'catalogue_id':row['catalogue_id'],'file_id':fid,'name':record['name'],'path':record['path'],'path_display':record['path_display'],'size':len(raw),'sha256':sha,'dropbox_content_hash':content_hash,'dimensions':dimensions,'utc':datetime.now(timezone.utc).isoformat()}
    return row,receipt
with ThreadPoolExecutor(max_workers=5) as pool:
    result=list(pool.map(download,rows))
rows=[r for r,receipt in result]
(OUT/'selected-products.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
(OUT/'fresh-download-receipts.json').write_text(json.dumps([receipt for row,receipt in result],ensure_ascii=False,indent=2)+'\n')
(OUT/'media-transformations.json').write_text('[]\n')
sheet=Image.new('RGB',(1500,440),'#f3f0eb');draw=ImageDraw.Draw(sheet)
for i,row in enumerate(rows):
    with Image.open(row['original_media_path']) as im:
        thumb=ImageOps.contain(im.convert('RGB'),(284,360))
    sheet.paste(thumb,(i*300+(300-thumb.width)//2,12))
    draw.text((i*300+8,380),row['title'],fill='black')
    draw.text((i*300+8,400),row['catalogue_id'],fill='black')
sheet.save(OUT/'contact-sheet.jpg',quality=92)
print(json.dumps({'verified_originals':len(rows),'verified_current_shop_pages':len(rows),'originals_unchanged':True}))
