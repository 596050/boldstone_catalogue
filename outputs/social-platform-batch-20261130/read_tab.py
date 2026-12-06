import json,os,sys,subprocess,tempfile
from pathlib import Path
from archi_ui import ROOT, OUT
allowed={r['tab_id']:r['window_id'] for r in json.loads((OUT/'reserved-tabs.json').read_text())['created_tabs']}
tid=int(sys.argv[1]);w=allowed[tid];js=sys.stdin.read()
with tempfile.NamedTemporaryFile('w',suffix='.js') as f:
    f.write('JSON.stringify((()=>{'+js+'})())');f.flush()
    inventory=json.loads(subprocess.check_output(['osascript',str(ROOT/'social-publisher/chrome.applescript'),'tab-state',str(w),str(tid)],text=True,timeout=18));url=next(t['url'] for row in inventory['windows'] for t in row['tabs'])
    r=subprocess.run(['osascript',str(ROOT/'social-publisher/chrome.applescript'),'inspect',str(w),str(tid),url,f.name],capture_output=True,text=True,timeout=19,check=True);print(r.stdout)
