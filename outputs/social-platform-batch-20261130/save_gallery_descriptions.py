"""Save product descriptions with the signed-in profile editor's own photo form."""
import json,time,urllib.request
from bs4 import BeautifulSoup
from archi_ui import OUT,action,atomic_json,utc
PURL='https://www.archilovers.com/sally-price-7212134/#photos'
rows=json.loads((OUT/'archilovers-gallery.json').read_text());posts={x['post_key']:x for x in json.loads((OUT/'posts.json').read_text())['posts']}
def view(body):return action(0,body,'inspect',PURL)
for row in rows:
    post=posts[row['post_key']];pid=row['url'].split('?')[-1];assert pid.isdigit()
    cap=post['title']+'. '+post['opening']+' Designed by Sally Price for Boldstone.'
    args=json.dumps({'id':pid,'url':row['url'],'description':cap})
    js="""const d="""+args+""";const own=document.querySelector('#photos-TAB .listphotoProfile[data-id="'+d.id+'"]');const field=own?.querySelector('textarea[placeholder="Add a description..."]');if(!field||field.dataset.id!==d.id||own.querySelector('a[href*="/gallery?"]').href!==d.url||!document.body.innerText.includes('Edit Profile')||!document.body.innerText.includes('Sally Price'))throw Error('Current photo or profile differs');const person=new URL(d.url).pathname.match(/^\/people\/(7212134)\/gallery$/);if(!person)throw Error('Wrong profile');if(field.value&&field.value!==d.description&&field.value!=='Botanical Form - White. Wall relief by Sally Price for Boldstone.')throw Error('Existing photo description requires review');const form=new URLSearchParams({Id:d.id,Description:d.description});window.__boldstoneCaptionSave={id:d.id,status:'pending'};fetch('/people/'+person[1]+'/photos',{method:'POST',credentials:'same-origin',body:form,headers:{'X-Requested-With':'XMLHttpRequest'},redirect:'error'}).then(async r=>{let detail='';if(!r.ok){try{const data=await r.json();detail=String(data.Message||data.message||data.ErrorMessage||'').split('\\n')[0].slice(0,175)}catch{}}window.__boldstoneCaptionSave={id:d.id,status:r.status,type:r.headers.get('content-type'),detail};}).catch(e=>{window.__boldstoneCaptionSave={id:d.id,status:'error',message:e.message}});return d.id;"""
    selected=action(0,js,'save-owned-photo-description',PURL);assert selected==pid
    deadline=time.monotonic()+20
    while True:
        v=view('return window.__boldstoneCaptionSave;')
        if v['id']==pid and v['status']!='pending':break
        if time.monotonic()>deadline:raise RuntimeError('Photo caption response is unresolved')
        time.sleep(.3)
    row['caption_response']=v;assert v['status']==200,v
    action(0,'location.reload();return true;','refresh-caption-readback',PURL)
    deadline=time.monotonic()+16
    while True:
        val=view("return document.querySelector('.listphotoProfile[data-id=\""+pid+"\"] textarea')?.value??null;")
        if val==cap:break
        if time.monotonic()>deadline:raise RuntimeError('Caption absent after reopening gallery '+row['title'])
        time.sleep(.3)
    req=urllib.request.Request(row['url']+'&readback='+str(time.time_ns()),headers={'Cache-Control':'no-cache','User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=16) as response:s=BeautifulSoup(response.read(),'html.parser')
    row.update(caption=cap,caption_verified_in_profile=True,caption_verified_publicly=cap in s.get_text(' ',strip=True) or cap in str(s),caption_readback_utc=utc())
    atomic_json(OUT/'archilovers-gallery.json',rows);print(row['title'],row['caption_verified_in_profile'],row['caption_verified_publicly'],flush=True)
