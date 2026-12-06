"""Operate the two reserved Archilovers tabs through normal, rendered browser controls."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT / 'social-publisher'))
from common import atomic_json, utc
from chrome import Chrome

TABS = json.loads((OUT / 'archilovers-tabs.json').read_text())['created_tabs']
PROBE = """
return {
 title: document.title, url: location.href,
 text: document.body.innerText.slice(0,8500),
 links: [...document.querySelectorAll('a[href]')].map(a=>[a.innerText.trim() || a.title || a.getAttribute('aria-label'), a.getAttribute('href')]).filter(([s,h])=>s && /project|story|stories|sally|boldstone|portfolio|upload|photo|logout|sign in|log in|edit/i.test(s+' '+(h||''))).slice(0,100),
 controls: [...document.querySelectorAll('main input, main textarea, main select, form input:not([type=hidden]), form select, form textarea, [contenteditable=true], button')].filter(e=>e.getClientRects().length && !['password','hidden'].includes(e.type)).slice(0,80).map(e=>({tag:e.tagName,type:e.type,id:e.id,name:e.name,text:(e.innerText||e.placeholder||e.title||'').slice(0,130)}))
};
"""
def state(which):
    row = TABS[which]
    p = subprocess.run(['/usr/bin/osascript', str(ROOT/'social-publisher/chrome.applescript'),'tab-state',str(row['window_id']),str(row['tab_id'])], capture_output=True,text=True,check=True,timeout=22)
    state = Chrome.normalize_inventory(json.loads(p.stdout))
    w,t = Chrome.find(state,row['window_id'],row['tab_id'])
    if w['active_tab_id']==row['tab_id'] or Chrome.target_foreground(state,row):
        raise RuntimeError('Task tab was selected')
    if t['url']!='about:blank' and urlsplit(t['url']).hostname!='www.archilovers.com':
        raise RuntimeError('Unexpected site: '+str(urlsplit(t['url']).hostname))
    return state,t

def action(which,body,label='inspect',expected=None):
    row = TABS[which]
    before,t=state(which)
    url=t['url']
    if expected and expected!=url:
        raise RuntimeError('Unexpected page '+url)
    script='(()=>{if(document.hasFocus()||location.href!=='+json.dumps(url)+')throw Error("TAB_CHANGED");'+body+'})()'
    expr='JSON.stringify((()=>{try{return '+script+'}catch(e){return {__archiError:String(e.message||e)}}})())'
    with tempfile.NamedTemporaryFile('w',suffix='.js',encoding='utf8') as js:
        js.write(expr);js.flush()
        p=subprocess.run(['/usr/bin/osascript',str(ROOT/'social-publisher/chrome.applescript'),'execute',str(row['window_id']),str(row['tab_id']),url,js.name],capture_output=True,text=True,timeout=23)
    if p.returncode:
        raise RuntimeError(p.stderr.strip()[-500:])
    after,_=state(which)
    with (OUT/'archilovers-focus.jsonl').open('a') as f:
        f.write(json.dumps({'utc':utc(),'operation':label,'tab_id':row['tab_id'],'before':Chrome.focus_stamp(before),'after':Chrome.focus_stamp(after),'target_remained_background':True})+'\n')
    value=json.loads(p.stdout)
    if isinstance(value,dict) and value.get('__archiError'):
        raise RuntimeError(value['__archiError'])
    return value

def navigate(which,url):
    assert urlsplit(url).scheme=='https' and urlsplit(url).hostname=='www.archilovers.com'
    return action(which,'location.assign('+json.dumps(url)+');return true;', 'navigate')
def snapshot(which, name):
    data=action(which,PROBE)
    atomic_json(OUT/('archilovers-'+name+'.json'),data)
    return data
if __name__=='__main__':
    role=int(sys.argv[1]);cmd=sys.argv[2]
    if cmd=='go':print(navigate(role,sys.argv[3]))
    elif cmd=='snap':
        value=snapshot(role,sys.argv[3]);print(json.dumps(value,ensure_ascii=False))
