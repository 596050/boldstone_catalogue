from pathlib import Path
import json,hashlib,io,urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageOps,ImageDraw
p=Path(__file__).resolve().parent; sources=json.loads((p/'archilovers-commission-sources.json').read_text())['sections']
d=p/'commissions';d.mkdir(exist_ok=True)
def get(item):
 i,j,u=item
 url=u['url'];assert 'squarespace' in url and url.startswith('https:')
 with urllib.request.urlopen(url+'?format=1500w',timeout=30) as r:raw=r.read()
 im=ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
 dest=d/f'{i}-{j}.jpg';im.thumbnail((1800,1800));im.save(dest,quality=93)
 return {'section':i,'index':j,'url':url,'path':str(dest.resolve()),'original_sha256':hashlib.sha256(raw).hexdigest(),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'size':im.size}
items=[(i,j,v) for i in [2,4,5,6] for j,v in enumerate(sources[i]['images']) if j>0]
rows=list(ThreadPoolExecutor(6).map(get,items));(d/'sources.json').write_text(json.dumps(rows,indent=2))
sheet=Image.new('RGB',(1110,960),'white');draw=ImageDraw.Draw(sheet)
for n,row in enumerate(rows):
 im=Image.open(row['path']);im.thumbnail((360,210));x=(n%3)*370;y=(n//3)*240;sheet.paste(im,(x+(360-im.width)//2,y));draw.text((x+10,y+212),f"{row['section']}-{row['index']}  {sources[row['section']]['headings'][0]}",fill='black')
sheet.save(d/'contact-sheet.jpg')
