"""Reconcile the existing success notification and run only remaining authorised deliveries."""
from pathlib import Path
import sys,json
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];sys.path.insert(0,str(ROOT/'social-publisher'))
from common import atomic_json,utc,read_json
from engine import Engine
from workflow import Workflow
from journal import Store
from google_fast import GoogleFastChrome
from settings import Settings
class CurrentWorkflow(Workflow):
    def wait_for_post_link(self,profile_id,locator,pattern,timeout=10):
        if profile_id=='sally_linkedin' and locator==[{'selector':'a[href]','name':'View post'}]:
            locator=[{'selector':'[role=alert] a[href*="/feed/update/urn:li:activity:"]','name':'View post'}]
        return super().wait_for_post_link(profile_id,locator,pattern,timeout)
settings=Settings();state=ROOT/'social-publisher/state';jobs=settings.jobs(OUT/'publish-manifest.json')
with Store(state) as store:
    for expected in jobs:
        j=store.get(expected['id']);pid=j['payload']['profile_id']
        if j['state']=='PUBLISHED':continue
        chrome=GoogleFastChrome(settings,state)
        try:
            wf=CurrentWorkflow(settings,chrome,state); engine=Engine(store,wf,settings.policy)
            if store.has_intent(j['id']):
                native=None
                if j['id']=='f205b054f4d136b17c159f1e93507b81':
                    d=read_json(OUT/'linkedin-controls-inspection.json'); match=[url for text,links in d['alerts'] if 'Post successful' in text for label,url in links if label=='View post'];assert len(set(match))==1;native=match[0]
                engine.reconcile(j['id'],native_url=native)
            else:
                if j['state']=='BLOCKED':store.change(j['id'],'QUEUED')
                engine.run(job_id=j['id'])
        except Exception as e:print(type(e).__name__,getattr(e,'code',''),str(e),flush=True)
        finally:chrome.close()
        j=store.get(expected['id']);print(j['payload']['title'],pid,j['state'],j['last_error'],flush=True)
    results=[]
    for expected in jobs:
        j=store.get(expected['id']);r={k:j[k] for k in ('id','post_key','state','last_error','receipt')};r.update(profile_id=j['payload']['profile_id'],title=j['payload']['title']);results.append(r)
    atomic_json(OUT/'publication-results.json',{'utc':utc(),'results':results,'complete':all(r['state']=='PUBLISHED' for r in results)})
    store.export();store.backup()
