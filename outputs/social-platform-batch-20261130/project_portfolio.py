"""Publish documented Boldstone commissions and read back their public project sheets."""
import json,re,sys,time,urllib.request
from pathlib import Path
from bs4 import BeautifulSoup
from archi_ui import OUT,action,navigate,state,atomic_json,utc
from archi_upload import upload

TEAM='https://www.archilovers.com/teams/752974/boldstone-sculpture.html'
MANAGER='https://www.archilovers.com/teams/752974/edit#projects'
SOURCES=json.loads((OUT/'commissions/sources.json').read_text())
DATA={
'knightsbridge':(5,'Courtyard Wall Sculptures and Water Feature, Knightsbridge','London','United Kingdom','A sculptural fountain and a series of wall reliefs for a shared residential garden in London',
 ['Sally Price designed a series of wall sculptures and a water feature for a shared residential courtyard in Knightsbridge, London.','The long relief measures 220 × 55 cm. Its narrow format draws the eye along the wall, while the fountain brings the spiral motif down to the level of the planting. The photographs show the pieces in the workshop and in the finished garden.'],
 ['Gardens, private greenery','Public art, sculptures'],'wall sculpture, water feature, garden sculpture, relief, courtyard',
 ['The Knightsbridge reliefs and fountain during manufacture and in the planted courtyard.','Profile of the curved wall relief, seen in low light across the surface.','A close view of the spiral form and opening of the water feature.']),
'riyadh':(2,'Dune and Spiral Wall Reliefs for a Palace Pool, Riyadh','Riyadh','Saudi Arabia','Eighteen cast wall panels around a private swimming pool',
 ['Sally Price designed 18 wall reliefs for the pool enclosure of a palace in Riyadh. Each panel measures 275 × 100 cm.','Broad dune ripples alternate with shell spirals around the pool. Boldstone cast the panels and applied the texture to their surfaces. The workshop photographs show the vertical scale of each relief before installation.'],
 ['Public art, sculptures'],'wall relief, cast sculpture, shell spiral, pool enclosure, dune ripple',
 ['Casting, finishing and installing the series of poolside reliefs.','A raised spiral and its shadow on one of the wall panels.','Detail of the parallel ridges of the dune-ripple relief.']),
'portman':(4,'Acanthus Wall Reliefs for the Portman Estate','London','United Kingdom','Art Deco interpretations of acanthus for private residential gardens',
 ['The Portman Estate commissioned Boldstone to make wall sculptures for the private gardens of several London residences. Sally Price took the acanthus leaf as her starting point, simplifying its curves into an Art Deco relief.','The larger panels measure 60 × 30 cm and the smaller ones 30 × 30 cm. The series includes bronze-effect, copper, silver-pewter and white-marble finishes.'],
 ['Gardens, private greenery','Public art, sculptures'],'acanthus, garden sculpture, Art Deco, relief panels',
 ['Panels installed on the garden walls of Portman Estate residences.','A close view of the inward curve in one of the reliefs.','The long tapering ribs of a stylised leaf.']),
'sconces':(8,'Azure Blue and Brass Wall Sconces, London','London','United Kingdom','A pair of sculptural lighting panels for a private entrance hall',
 ['For the entrance hall of a London residence, Sally Price designed wall sconces that pair azure-blue panels with brass columns. Flexible LED lighting sits alongside the brass and illuminates the patterned surfaces.','The large panels measure 100 × 16 × 4 cm. Against the broad plaster walls, their narrow vertical form gives the colour and the warm metal a distinct outline.'],
 ['Residential Interior Design'],'sculptural lighting, wall sconces, brass, azure blue, Art Deco',
 ['The long wall sconces and close views of the azure-blue panels.','Detail of the blue stone-effect surface.','The central brass strip alongside the blue and pale patterned panel.']),
'spa':(6,'Marine Wall Reliefs for Spa Sirène at The Royal Yacht','Saint Helier','Jersey','Ripple, shell and ammonite reliefs for a hotel spa in Jersey',
 ['Sally Price designed a series of wall reliefs for Spa Sirène at The Royal Yacht in Saint Helier. The largest ripple panels each measure 275 × 80 cm.','The ammonite relief spans 120 × 120 cm, while Shellwave between Moons measures 100 × 66 cm. The series moves from the close coil of a shell to bands of waves that run the length of a panel.'],
 ['Public art, sculptures'],'spa interiors, wall sculpture, ammonite, ripple, marine relief',
 ['The wall reliefs installed in rooms and circulation spaces at the spa.','The circular ammonite relief divided between two panels.','A detail of the ripple pattern across a pale panel.'])
}
def js(data):
    return json.dumps(data,ensure_ascii=True)
def call(code,label='inspect'):
    return action(1,code,label)
def wait(code,seconds=25):
    deadline=time.monotonic()+seconds
    while True:
        got=call(code)
        if got:return got
        if time.monotonic()>deadline:raise RuntimeError('Native control did not settle: '+code[:65])
        time.sleep(.35)
def public(url):
    route=url+('?' if '?' not in url else '&')+'readback='+str(time.time_ns())
    req=urllib.request.Request(route,headers={'Cache-Control':'no-cache','User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=18) as r:
        assert r.status==200
        return r.read()
def public_check(url,title,desc,ids):
    raw=public(url);s=BeautifulSoup(raw,'html.parser');t=s.get_text(' ',strip=True)
    credit=[a.parent.get_text(' ',strip=True) for a in s.select('a[href="/teams/752974/boldstone-sculpture.html"]')]
    matched=[v for v in ids if str(v).encode() in raw]
    assert (title in s.title.get_text() and 'Boldstone Sculpture Artist' in credit and re.search(r'Published\s*11/30/2026',t) and all(value in t for value in desc) and len(ids)==len(matched)==3), (s.title.get_text(),credit,matched,[v in t for v in desc])
    return {'title':title,'native_url':url,'state':'PUBLICLY_VERIFIED','public_project_ids':matched,'credit':'Boldstone Sculpture — Artist','public_readback_utc':utc(),'publication_date':'2026-11-30','response_sha256':__import__('hashlib').sha256(raw).hexdigest()}
def evidence():
    ids=call("""return [...document.querySelectorAll('.uploader[data-template="projectImages.Photos"] .items .image-item')].map(e=>e.querySelector('a[href*="/gallery?"]')?.href.match(/gallery\?(\d+)/)?.[1]||e.querySelector('li[data-gallery]')?.getAttribute('data-gallery').match(/gallery\?(\d+)/)?.[1]);""")
    urls=call("""return [...document.querySelectorAll('a[href]')].map(a=>a.href).filter(h=>h.startsWith(location.origin+location.pathname.replace('/edit','/'))&&h.endsWith('.html'));""")
    assert ids and all(ids) and urls
    return list(dict.fromkeys(urls))[0],ids
def fill_project(v, pid):
    sec,title,city,country,sub,desc,categories,keywords,captions=v
    call("""const a=[...document.querySelectorAll('a')].find(e=>e.innerText.trim()==='General Data');a.click();return true;""",'open-project-data')
    call("""const d="""+js({'title':title,'sub':sub,'desc':desc,'categories':categories,'keywords':keywords})+""";if(document.querySelector('#projectDetails_Title').value!==d.title)throw Error('Project title changed');const set=(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))};set(document.querySelector('#projectDetails_SubTitle'),d.sub);const ed=document.querySelector('#txtArea_ifr').contentDocument,body=ed.body;const html=d.desc.map(t=>{const e=document.createElement('p');e.textContent=t;return e.outerHTML}).join('');body.focus();ed.execCommand('selectAll',false);ed.execCommand('insertHTML',false,html);body.dispatchEvent(new Event('change',{bubbles:true}));body.blur();set(document.querySelector('#txtArea'),html);const type=document.querySelector('#projectDetails_Type');set(type,[...type.options].find(o=>o.text==='Completed works').value);set(document.querySelector('#projectDetails_Link1'),'https://boldstonesculpture.com/projects');set(document.querySelector('#projectDetails_Keywords'),d.keywords);for(const n of d.categories){const l=[...document.querySelectorAll('label')].find(l=>l.innerText.trim().toLowerCase()===n.toLowerCase());if(l){const c=document.getElementById(l.htmlFor);if(!c.checked)c.click()}}document.querySelector('button#Save').click();return true;""",'save-project-details')
    call("""[...document.querySelectorAll('a')].find(a=>a.innerText.trim()==='Project Authors').click();return true;""",'open-credits')
    call("""const r=document.querySelector('#ProjectMembership_0__ProjectRoleId');if(!r?.closest('.ui-tabs-panel')?.innerText.includes('Boldstone Sculpture'))throw Error('Team credit missing');r.value=[...r.options].find(o=>o.text==='Artist').value;r.dispatchEvent(new Event('change',{bubbles:true}));document.querySelector('button#Save').click();return true;""",'save-artist-credit')
    call("""document.querySelector('a[href="#images-TAB"]').click();return true;""",'open-project-images')
    wait('return location.hash==="#images"&&document.querySelector(\'.uploader[data-template="projectImages.Photos"] input[type=file]\')!==null;')
    url=state(1)[1]['url'];assert '/projects/'+pid+'/edit#images' in url
    source=[r for r in SOURCES if r['section']==sec];assert len(source)==3
    for rec,cap in zip(source,captions):
        ix=rec['index'];key=pid+'-'+str(ix)
        count=call("""return document.querySelectorAll('.uploader[data-template="projectImages.Photos"] .items .image-item').length;""")
        if count<ix:
            assert count==ix-1
            if not (OUT/('archilovers-upload-'+key+'.json')).exists():upload(1,rec['path'],cap.rstrip('.'),'.uploader[data-template="projectImages.Photos"] input[type=file]',url,key,rec['sha256'])
            wait("""return [...document.querySelectorAll('.uploader[data-template="projectImages.Photos"] .items .image-item img')].filter(e=>e.naturalWidth>0).length>="""+str(ix)+';')
    call("""const c="""+js(captions)+""";const rows=[...document.querySelectorAll('.uploader[data-template="projectImages.Photos"] .items .image-item textarea')];if(rows.length!==3)throw Error('Wrong photo count');rows.forEach((e,i)=>{e.value=c[i];e.dispatchEvent(new Event('change',{bubbles:true}))});document.querySelector('button#Save').click();return true;""",'save-project-image-captions')
def run(slug):
    v=DATA[slug];sec,title,city,country,sub,desc,categories,keys,caps=v
    site=OUT/('archilovers-project-'+slug+'.json');attempt=OUT/('archilovers-project-'+slug+'-creation.json')
    if site.exists() and json.loads(site.read_text()).get('state')=='PUBLICLY_VERIFIED':return
    if slug=='knightsbridge':
        url='https://www.archilovers.com/projects/354487/courtyard-wall-sculptures-and-water-feature-knightsbridge.html';ids=evidence()[1];atomic_json(site,public_check(url,title,desc,ids));return
    if attempt.exists():
        rec=json.loads(attempt.read_text());pid=rec.get('id');assert pid,'Resolve the original creation before repeating';navigate(1,'https://www.archilovers.com/projects/'+pid+'/edit');wait("return !!document.querySelector('#projectDetails_Title');")
    else:
        publicteam=BeautifulSoup(public(TEAM),'html.parser');assert title.casefold() not in publicteam.get_text(' ',strip=True).casefold()
        navigate(1,MANAGER);wait("return [...document.querySelectorAll('button')].some(e=>e.getClientRects().length&&e.innerText.trim()==='Add a new project')&&document.body.innerText.includes('Boldstone Sculpture');")
        exists=call("return document.querySelector('#projects-TAB').innerText.toLowerCase().includes("+js(title.lower())+");");assert not exists
        call("""const buttons=[...document.querySelectorAll('button')].filter(e=>e.innerText.trim()==='Add a new project'&&e.getClientRects().length);if(buttons.length!==1)throw Error('New project button ambiguous');buttons[0].click();return true;""",'open-project-wizard')
        wait("return !!document.querySelector('#ProjectTitle')?.getClientRects().length;")
        result=call("""const title=document.querySelector('#ProjectTitle'),ct=document.querySelector('#ProjectShortCountry'),cy=document.querySelector('#ProjectCity');if(title.value||!document.querySelector('#AddToTeam:checked')||document.querySelector('#Teams').value!=='752974')throw Error('Wrong team');const o=[...ct.options].find(o=>o.text==="""+js(country)+""");if(!o)return {missingCountry:true};title.value="""+js(title)+""";title.dispatchEvent(new Event('input',{bubbles:true}));ct.value=o.value;ct.dispatchEvent(new Event('change',{bubbles:true}));cy.value="""+js(city)+""";cy.dispatchEvent(new Event('input',{bubbles:true}));cy.dispatchEvent(new KeyboardEvent('keyup',{bubbles:true,key:'a',keyCode:65,which:65}));return {country:ct.value};""",'enter-project-location')
        if result.get('missingCountry'):raise RuntimeError('Country absent from native city picker: '+country)
        wait("return [...document.querySelectorAll('td.projectLocation_CityResultCell')].some(e=>e.innerText.trim()==="+js(city)+"&&e.getClientRects().length);")
        call("""const e=[...document.querySelectorAll('td.projectLocation_CityResultCell')].filter(e=>e.innerText.trim()==="""+js(city)+"""&&e.getClientRects().length);if(e.length!==1)throw Error('Ambiguous city');e[0].click();return e[0].innerText;""",'select-project-city')
        with attempt.open('x') as f:json.dump({'title':title,'team':'752974','city':city,'state':'CREATE_INTENT','utc':utc()},f)
        call("""const b=document.querySelector('#okButton');if(!b||b.disabled||document.querySelector('#ProjectTitle').value!=="""+js(title)+"""||!document.querySelector('#AddToTeam:checked')||document.querySelector('#Teams').value!=='752974')throw Error('Wrong creation target');b.click();return true;""",'create-team-project')
        pid=wait("return location.pathname.match(/^\\/projects\\/(\\d+)\\/edit$/)?.[1]||false;")
        atomic_json(attempt,{'title':title,'team':'752974','city':city,'id':pid,'state':'CREATED','utc':utc()});wait("return !!document.querySelector('#txtArea_ifr')?.contentDocument?.body;")
    fill_project(v,pid)
    url,ids=evidence()
    for n in range(5):
        try:
            row=public_check(url,title,desc,ids);atomic_json(site,row);return
        except (AssertionError, OSError) as e:
            if n==4:raise
            time.sleep(2)
if __name__=='__main__':
    for slug in sys.argv[1:]:
        try:run(slug);print(slug,'VERIFIED',flush=True)
        except Exception as e:
            print(slug,type(e).__name__,str(e),flush=True)
            if slug=='knightsbridge':break
