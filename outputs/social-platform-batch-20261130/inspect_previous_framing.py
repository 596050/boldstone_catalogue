import json,sys,subprocess,tempfile,time,urllib.request,io
from pathlib import Path
from urllib.parse import urlsplit
from PIL import Image,ImageOps,ImageStat,ImageChops,ImageDraw
p=Path(__file__).resolve().parent;root=p.parents[1];sys.path.insert(0,str(root/'social-publisher'))
from chrome import Chrome
from settings import Settings
from common import atomic_json,utc
settings=Settings();c=Chrome(settings,p/'framing-state');tid=json.loads((p/'instagram-framing-reader.json').read_text())['created_tabs'][0];name='boldstone_instagram';u='https://www.instagram.com/boldstonesculpture/'
if name not in c.bindings:c.bind(name,tid['window_id'],tid['tab_id'])
def read(js):
 b,_=c.bound(name)
 with tempfile.NamedTemporaryFile('w',suffix='.js') as f:
  f.write('JSON.stringify((()=>{'+js+'})())');f.flush()
  return json.loads(c.apple(['inspect',b['window_id'],b['tab_id'],b['url'],f.name]))
c.navigate(name,u,recovery=True);time.sleep(1)
g=read("""return [...document.querySelectorAll('a[href*="/p/"]')].map(a=>({url:a.href,alt:a.querySelector('img')?.alt||''}));""")
print('grid',[(x['url'].split('/')[-2],x['alt'][:75]) for x in g[:12]],flush=True)
old=json.loads((root/'outputs/social-platform-batch-20261128/posts.json').read_text())['posts'];res=[]
for row in old:
 if not any(k in row['title'] for k in ['Lunar Spiral III','Lunar Wave']):continue
 matched=[x for x in g if row['title'].casefold() in x['alt'].casefold() or row['opening'].casefold() in x['alt'].casefold() or row['alt_text'].casefold() in x['alt'].casefold()];print('matched',row['title'],len(matched),flush=True)
 if len(matched)!=1:continue
 c.navigate(name,matched[0]['url'],recovery=True)
 j=read("""const post=[...document.querySelectorAll('main,article')].find(e=>e.innerText.includes('boldstonesculpture'));return {text:post?.innerText.slice(0,3000),images:[...document.querySelectorAll('article img,main img')].filter(e=>e.naturalWidth>400).map(e=>({alt:e.alt,url:e.currentSrc||e.src,w:e.naturalWidth,h:e.naturalHeight,rw:e.getBoundingClientRect().width,rh:e.getBoundingClientRect().height,fit:getComputedStyle(e).objectFit}))};""")
 near=[im for im in j['images'] if row['alt_text'].casefold() in im['alt'].casefold() or row['title'].casefold() in im['alt'].casefold()]
 if len(near)!=1:continue
 im=near[0];src=Path(row['media_path']);orig=Image.open(src).convert('RGB');req=urllib.request.Request(im['url'],headers={'User-Agent':'Mozilla/5.0'})
 with urllib.request.urlopen(req,timeout=15) as rr:display=Image.open(io.BytesIO(rr.read())).convert('RGB')
 f=p/'previous-instagram-framing';f.mkdir(exist_ok=True);display.save(f/(row['post_key']+'.jpg'),quality=94)
 ratio=display.width/display.height;crop_h=min(orig.height,round(orig.width/ratio));best=(1e6,0)
 for y in range(0,orig.height-crop_h+1):
  v=ImageStat.Stat(ImageChops.difference(orig.crop((0,y,orig.width,y+crop_h)).resize((44,60)),display.resize((44,60)))).mean
  if sum(v)/3<best[0]:best=(sum(v)/3,y)
 res.append({'title':row['title'],'post_key':row['post_key'],'url':matched[0]['url'],'original':list(orig.size),'delivered':list(display.size),'css_image_box':[im['rw'],im['rh']],'object_fit':im['fit'],'crop_top_pixels_estimated':best[1],'crop_bottom_pixels_estimated':orig.height-crop_h-best[1],'mean_pixel_difference':best[0],'local_photo':str(f/(row['post_key']+'.jpg'))})
atomic_json(p/'previous-instagram-framing.json',{'checked_utc':utc(),'results':res,'grid_matches':g[:15]});c.close()
