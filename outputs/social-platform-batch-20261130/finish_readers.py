import json,subprocess,sys,tempfile
from pathlib import Path
out=Path(__file__).resolve().parent;root=out.parents[1];sys.path.insert(0,str(root/'social-publisher'))
from chrome import Chrome
from settings import Settings
from common import read_json,atomic_json,utc
c=Chrome(Settings(),out/'browser-state')
t=read_json(out/'reserved-tabs.json')['created_tabs'];a=read_json(out/'archilovers-tabs.json')['created_tabs'];i=read_json(out/'instagram-framing-reader.json')['created_tabs'][0]
drafts=read_json(out/'native-draft-results.json')['drafts'];ids={r['tab_id'] for r in drafts};result=[]
google_or_li={r['receipt']['native_url'] for r in read_json(out/'publication-results.json')['results']};framing={r['url'] for r in read_json(out/'previous-instagram-framing.json')['results']}
expected=[(t[2],google_or_li,'published post reader'),(a[0],{'https://www.archilovers.com/sally-price-7212134/#photos'},'portfolio reader'),(a[1],{'https://www.archilovers.com/projects/354492/edit#images'},'saved project editor'),(i,framing,'Instagram framing reader')]
for row,urls,kind in expected:
    wid,tid=row['window_id'],row['tab_id'];assert tid not in ids
    try:
        inv=c.state_for(row);w,tab=c.find(inv,wid,tid);url=tab['url'];assert url in urls and w['active_tab_id']!=tid and not c.target_foreground(inv,row)
        probe='return true'
        if kind=='saved project editor':probe="""return document.querySelector('#Save')?.classList.contains('disabled') && document.querySelector('#Project_IsPublished')?.checked && [...document.querySelectorAll('.uploader[data-template="projectImages.Photos"] textarea')].every(t=>t.value.trim())"""
        if kind=='portfolio reader':probe="""return Array.from(document.querySelectorAll('#photos-TAB .listphotoProfile textarea')).length===5 && Array.from(document.querySelectorAll('#photos-TAB .listphotoProfile textarea')).every(t=>t.value.includes('Sally Price for Boldstone'))"""
        src='JSON.stringify((()=>{if(document.hasFocus())return false;'+probe+'})())'
        with tempfile.NamedTemporaryFile('w',suffix='.js') as f:
            f.write(src);f.flush();assert c.apple(['inspect',wid,tid,url,f.name])=='true'
        script='''on run argv
tell application "Google Chrome"
set w to window id ((item 1 of argv) as integer)
set t to tab id ((item 2 of argv) as integer) of w
if mode of w is not "normal" then error "Unexpected window"
if ((id of active tab of w) as integer) is ((item 2 of argv) as integer) then error "The tab is selected"
if URL of t is not item 3 of argv then error "The tab has changed"
close t
end tell
end run'''
        subprocess.run(['osascript','-',str(wid),str(tid),url],input=script,text=True,capture_output=True,check=True,timeout=12)
        result.append({'tab_id':tid,'purpose':kind,'state':'CLOSED_OWNED_READER'})
    except Exception as e:result.append({'tab_id':tid,'purpose':kind,'state':'RETAINED','reason':str(e)})
inv=c.inventory();current={t['tab_id']:t['title'] for w in inv['windows'] for t in w['tabs'] if t['tab_id'] in ids}
assert len(current)==10 and all('Draft' in title for title in current.values())
atomic_json(out/'final-reader-cleanup.json',{'utc':utc(),'readers':result,'retained_labelled_tabs':current})
print(json.dumps(result));c.close()
