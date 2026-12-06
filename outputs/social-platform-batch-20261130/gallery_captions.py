import json,sys,time,urllib.request
from bs4 import BeautifulSoup
from archi_ui import OUT,action,atomic_json,utc
gallery=json.loads((OUT/'archilovers-gallery.json').read_text());posts={r['post_key']:r for r in json.loads((OUT/'posts.json').read_text())['posts']};assert len(gallery)==5
for row in gallery:
    post=posts[row['post_key']];num=row['url'].split('?')[-1];assert num.isdigit()
    cap=post['title']+'. '+post['opening']+' '+post['description']+' Designed by Sally Price for Boldstone.'
    loc='.listphotoProfile[data-id="'+num+'"] textarea[placeholder="Add a description..."]'
    val=action(0,'const e=document.querySelector('+json.dumps(loc)+');if(!e||e.dataset.id!=='+json.dumps(num)+')throw Error("Photo record changed");if(e.value&&e.value!=='+json.dumps(cap)+')throw Error("Existing caption differs");e.dispatchEvent(new FocusEvent("focus",{bubbles:false,composed:true}));e.dispatchEvent(new FocusEvent("focusin",{bubbles:true,composed:true}));e.value='+json.dumps(cap)+';e.dispatchEvent(new Event("input",{bubbles:true}));e.dispatchEvent(new Event("change",{bubbles:true}));e.dispatchEvent(new FocusEvent("blur",{bubbles:false,composed:true}));e.dispatchEvent(new FocusEvent("focusout",{bubbles:true,composed:true}));return e.value;','caption-gallery-photo');assert val==cap;row['caption']=cap
    time.sleep(.3)
time.sleep(1)
action(0,'location.reload();return true;','refresh-caption-readback')
for row in gallery:
    num=row['url'].split('?')[-1];deadline=time.monotonic()+18
    while True:
        val=action(0,"return document.querySelector('.listphotoProfile[data-id=\""+num+"\"] textarea')?.value||null;")
        if val==row['caption']:break
        if time.monotonic()>deadline:raise RuntimeError('Saved caption unavailable: '+row['title'])
        time.sleep(.5)
    req=urllib.request.Request(row['url']+'&readback='+str(time.time_ns()),headers={'User-Agent':'Mozilla/5.0','Cache-Control':'no-cache'})
    with urllib.request.urlopen(req,timeout=15) as res:raw=res.read()
    public=BeautifulSoup(raw,'html.parser')
    row['caption_verified_in_profile']=True;row['caption_verified_publicly']=row['caption'] in public.get_text(' ',strip=True) or row['caption'] in str(public);row['caption_readback_utc']=utc()
    print(row['title'],row['caption_verified_publicly'],flush=True)
atomic_json(OUT/'archilovers-gallery.json',gallery)
