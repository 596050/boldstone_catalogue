"""Select an authorised local portfolio photograph in the native Archilovers file input."""
import base64, hashlib, json, mimetypes, re, sys
from pathlib import Path
from archi_ui import action, OUT, utc

def upload(which, path, title, selector, url, key, expected_sha=None):
    raw=Path(path).read_bytes()
    sha=hashlib.sha256(raw).hexdigest()
    if expected_sha:
        assert sha==expected_sha
    receipt=OUT/('archilovers-upload-'+key+'.json')
    if receipt.exists():
        raise RuntimeError('Existing upload intent. Inspect the native gallery.')
    name=title+Path(path).suffix
    prefix='const el=document.querySelectorAll('+json.dumps(selector)+');if(el.length!==1||el[0].disabled)throw Error("Unique file input required");'
    marker='__boldstoneArchiloversPhoto'
    for i in range(0,len(raw),320000):
        block=base64.b64encode(raw[i:i+320000]).decode()
        body=prefix+('window.'+marker+'={sha:'+json.dumps(sha)+',parts:[]};' if i==0 else '')+'const m=window.'+marker+';if(m.sha!=='+json.dumps(sha)+'||m.parts.length!=='+str(i//320000)+')throw Error("Chunk mismatch");m.parts.push(Uint8Array.from(atob('+json.dumps(block)+'),c=>c.charCodeAt(0)));return m.parts.length;'
        action(which,body,'prepare-file-bytes',url)
    data={'utc':utc(),'sha256':sha,'bytes':len(raw),'name':name,'expected_page':url,'state':'FILE_INPUT_INTENT'}
    with receipt.open('x') as f:json.dump(data,f)
    mime=mimetypes.guess_type(name)[0]
    body=prefix+'const m=window.'+marker+';if(m.sha!=='+json.dumps(sha)+' || m.dispatched)throw Error("Upload state mismatch");const file=new File(m.parts,'+json.dumps(name)+',{type:'+json.dumps(mime)+'});if(file.size!=='+str(len(raw))+')throw Error("Wrong file size");const dt=new DataTransfer();dt.items.add(file);el[0].files=dt.files;m.dispatched=true;el[0].dispatchEvent(new Event("change",{bubbles:true}));m.parts=[];return {dispatched:true,name:file.name,size:file.size};'
    result=action(which,body,'select-file',url)
    receipt.write_text(json.dumps({**data,'state':'FILE_SELECTED','file_input':result},indent=2))
    return result
if __name__=='__main__':
    ix=int(sys.argv[1])
    post=json.loads((OUT/'posts.json').read_text())['posts'][ix]
    print(upload(0,post['media_path'],post['title'],'.uploader[data-template="Photos"] input[type=file]','https://www.archilovers.com/sally-price-7212134/#photos',post['post_key'],post['media_sha256']),flush=True)
