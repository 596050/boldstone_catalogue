"""Read the original uncertain Google records; never submit a post."""
from pathlib import Path
import json,sys
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
sys.path.insert(0,str(ROOT/'social-publisher'))
from settings import Settings
from google_fast import GoogleFastChrome
from workflow import Workflow
from engine import Engine
from journal import Store
from common import atomic_json,utc

settings=Settings();state=ROOT/'social-publisher/state';jobs=settings.jobs(OUT/'publish-manifest.json')
with Store(state) as store:
    before=sum(e['kind']=='PUBLISH_INTENT' for e in store.ledger)
    results=[]
    for expected in jobs:
        job=store.get(expected['id'])
        if job['payload']['platform']!='google_business_profile' or not store.has_intent(job['id']) or job['state']=='PUBLISHED':continue
        chrome=GoogleFastChrome(settings,state)
        try:
            receipt=Engine(store,Workflow(settings,chrome,state),settings.policy).reconcile(job['id'])
            result={'job_id':job['id'],'title':job['payload']['title'],'state':'PUBLISHED','native_url':receipt['native_url']}
        except Exception as error:
            result={'job_id':job['id'],'title':job['payload']['title'],'state':store.get(job['id'])['state'],'code':getattr(error,'code',type(error).__name__),'detail':str(error)}
        finally:chrome.close()
        results.append(result);atomic_json(OUT/'google-reconciliation.json',{'utc':utc(),'results':results,'new_publish_intents':0})
        print(json.dumps(result,ensure_ascii=False),flush=True)
    assert sum(e['kind']=='PUBLISH_INTENT' for e in store.ledger)==before
    store.export();store.backup()
