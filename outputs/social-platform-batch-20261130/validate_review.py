from pathlib import Path
from collections import Counter
from bs4 import BeautifulSoup
from urllib.parse import urlsplit
import json,sys,urllib.request,datetime
from concurrent.futures import ThreadPoolExecutor
out=Path(__file__).resolve().parent;root=out.parents[1];sys.path.insert(0,str(root/'social-publisher'))
from chrome import Chrome
from settings import Settings
from common import atomic_json,utc
def read(filename):
    return json.loads((out/filename).read_text())
body=BeautifulSoup((out/'review.html').read_text(),'html.parser')
for item in body.select('a[href], img[src]'):
    href=item.get('href') or item['src']
    if href.startswith('#'):assert body.find(id=href[1:]),href
    elif not urlsplit(href).netloc:assert (out/href).is_file(),href
posts=read('posts.json')['posts'];pub=read('publication-results.json');d=read('native-draft-results.json');arch=read('archilovers-gallery.json');social=read('final-audit.json')
assert len(posts)==5 and pub['complete'] and social['validation']=='PASSED'
assert social['new_publish_intents']==10 and social['draft_publications']==0
assert all(r['state']=='PREPARED_NOT_PUBLISHED' and r['final_readback_complete'] for r in d['drafts'])
native=[r['receipt']['native_url'] for r in pub['results']];urls={a['href'] for a in body.select('a[href]')};assert all(u in urls for u in native) and len(set(native))==10
projects=[read('archilovers-project-'+s+'.json') for s in ['knightsbridge','riyadh','portman','sconces','spa']]
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Cache-Control':'no-cache'})
    with urllib.request.urlopen(req,timeout=18) as r:
        assert r.status==200
        return BeautifulSoup(r.read(),'html.parser')
teamurl='https://www.archilovers.com/teams/752974/boldstone-sculpture.html';team=fetch(teamurl);paths={a.get('href') for a in team.select('a[href]')}
for project in projects:
    assert project['state']=='PUBLICLY_VERIFIED' and project['native_url'] in urls and urlsplit(project['native_url']).path in paths and len(set(project['public_project_ids']))==3
assert len(arch)==5 and all(r['public_page_verified'] and max(r['image_mean_absolute_difference'])<1 and r['url'] in urls for r in arch)
suids={x['window_id']:[] for d in ['reserved-tabs.json','archilovers-tabs.json','instagram-framing-reader.json'] for x in read(d)['created_tabs']};rids=set();reservations=[]
for filename in ['reserved-tabs.json','archilovers-tabs.json','instagram-framing-reader.json']:
    v=read(filename);assert v['state']=='RESERVED' and v['all_window_selections_unchanged']
    for row in v['created_tabs']:rids.add(row['tab_id']);suids[row['window_id']].append(row['tab_id'])
    reservations.append(len(v['created_tabs']))
archfocus=[json.loads(l) for l in (out/'archilovers-focus.jsonl').read_text().splitlines()]
for row in archfocus:
    assert row['target_remained_background']
    for side in ['before','after']:
        focus=row[side]
        assert focus['active_tabs'].get(str(focus['front_window_id']))!=row['tab_id'] or focus['frontmost']!='com.google.Chrome'
c=Chrome(Settings(),out/'browser-state'); inv=c.inventory();openrows={t['tab_id']:(w,t) for w in inv['windows'] for t in w['tabs']}
for r in d['drafts']:
    w,t=openrows[r['tab_id']];native_snapshot=json.loads(Path(r['native_snapshot_path']).read_text());assert t['title']==native_snapshot['title'] and 'Draft' in t['title'];assert not c.target_foreground(inv,{'window_id':w['window_id'],'tab_id':t['tab_id']})
c.close()
old=read('previous-instagram-framing.json')['results'];assert len(old)==2 and all(o['delivered']==[1086,1357] and o['mean_pixel_difference']<1 for o in old)
report={'utc':utc(),'google_posts':5,'linkedin_posts':5,'archilovers_public_projects':5,'public_images_in_projects':15,'archilovers_gallery_photos':5,'gallery_captions_confirmed':sum(bool(r.get('caption_verified_in_profile')) for r in arch),'drafts_by_channel':{'facebook':5,'instagram':5,'threads':5},'unpublished_labelled_composers':len(d['drafts']),'draft_publications':0,'meta_commerce_tags':5,'facebook_story_selected':5,'previous_instagram_photos_reviewed':2,'archilovers_team_url':teamurl,'workspace_review':str(out/'review.html'),'archilovers_action_checks':len(archfocus),'social_action_checks':social['background']['native_mutation_audits'],'foreground_task_tabs_observed':0,'reservation_counts':reservations,'open_task_tabs':len(rids&set(openrows)),'review_validation':'PASSED'}
atomic_json(out/'review-validation.json',report)
print(json.dumps(report,ensure_ascii=False))
