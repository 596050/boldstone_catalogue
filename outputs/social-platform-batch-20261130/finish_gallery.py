from pathlib import Path
import io,json,time,urllib.request,hashlib
from PIL import Image, ImageChops, ImageStat
from bs4 import BeautifulSoup
from archi_ui import OUT,action,utc,atomic_json
from archi_upload import upload
url='https://www.archilovers.com/sally-price-7212134/#photos'
posts=json.loads((OUT/'posts.json').read_text())['posts']
def gallery():
    return action(0,"return [...document.querySelectorAll('#photos-TAB a[href*=\"/gallery?\"]')].map(a=>({url:a.href,image:a.querySelector('img')?.src})).filter(x=>x.image);",expected=url)
def fresh_gallery():
    action(0,'location.reload();return true;','refresh-portfolio',url)
    deadline=time.monotonic()+36
    while time.monotonic()<deadline:
        try:
            val=gallery()
            if val:return val
        except Exception:pass
        time.sleep(.5)
    return []
def check(post,items):
    with Image.open(post['media_path']) as im: expected=im.convert('RGB').resize((48,48))
    matched=[]
    for item in items:
        with urllib.request.urlopen(item['url'],timeout=14) as public:
            assert public.status==200
            soup=BeautifulSoup(public.read(),'html.parser')
        assert 'Sally Price' in soup.title.get_text()
        assert soup.select_one('meta[property="og:url"]')['content']==item['url']
        full=soup.select_one('meta[property="og:image"]')['content'];assert full.startswith('https://img.edilportale.com/profile-image/')
        with urllib.request.urlopen(full,timeout=16) as resp:raw=resp.read()
        im=Image.open(io.BytesIO(raw)).convert('RGB')
        vals=ImageStat.Stat(ImageChops.difference(expected,im.resize((48,48)))).mean
        if max(vals)<5:matched.append({**item,'public_image':full,'public_page_verified':True,'image_size':list(im.size),'image_mean_absolute_difference':vals,'image_sha256':hashlib.sha256(raw).hexdigest()})
    assert len(matched)<=1, 'Ambiguous image match'
    return matched[0] if matched else None
results=[]
for i,post in enumerate(posts):
    entries=gallery()
    row=check(post,entries)
    if not row:
        key=post['post_key']
        if not (OUT/('archilovers-upload-'+key+'.json')).exists():
            upload(0,post['media_path'],post['title'],'.uploader[data-template="Photos"] input[type=file]',url,key,post['media_sha256'])
        time.sleep(2)
        for j in range(4):
            entries=fresh_gallery()
            row=check(post,entries)
            if row:break
            time.sleep(3)
    assert row, 'Gallery has not confirmed '+post['title']
    results.append({'post_key':post['post_key'],'title':post['title'],'verified_utc':utc(),**row});atomic_json(OUT/'archilovers-gallery.json',results);print(post['title'],row['url'],flush=True)
