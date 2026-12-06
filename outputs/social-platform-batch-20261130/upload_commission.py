import json,sys,time
from archi_ui import OUT,action,atomic_json
from archi_upload import upload
i=int(sys.argv[1]);pid=sys.argv[2];slug=sys.argv[3];url='https://www.archilovers.com/projects/'+pid+'/edit#images'
source=json.loads((OUT/'commissions/sources.json').read_text());names={5:['Knightsbridge courtyard and workshop','Knightsbridge wall relief detail','Knightsbridge fountain detail'],2:['Riyadh pool sculptures and workshop','Riyadh spiral wall relief','Riyadh dune ripple detail'],4:['Portman Estate garden installations','Portman Estate spiral detail','Portman Estate acanthus detail']}
sel='.uploader[data-template="projectImages.Photos"]'
for record in [r for r in source if r['section']==i]:
    j=record['index'];key=slug+'-'+str(j); receipt=OUT/('archilovers-upload-'+key+'.json')
    if not receipt.exists():
        print(upload(1,record['path'],names[i][j-1],sel+' input[type=file]',url,key,record['sha256']),flush=True)
    deadline=time.monotonic()+40
    while True:
        snapshot=action(1,"const u=document.querySelector("+json.dumps(sel)+");return {items:u.querySelector('.items')?.innerHTML.slice(0,9000),count:u.querySelector('.items')?.children.length,text:u.innerText.slice(0,400),images:[...u.querySelectorAll('.items img')].map(e=>({src:e.src,width:e.naturalWidth,height:e.naturalHeight})),inputs:[...u.querySelectorAll('.items input:not([type=hidden]),.items textarea')].map(e=>[e.type,e.name,e.placeholder,e.value])};",expected=url)
        if len(snapshot['images'])>=j and all(im['width'] for im in snapshot['images']):break
        if time.monotonic()>=deadline:break
        time.sleep(.7)
    atomic_json(OUT/(slug+'-images-'+str(j)+'.json'),snapshot)
    print('Native project images',len(snapshot['images']),snapshot['text'][:290],flush=True)
    if len(snapshot['images'])<j:raise RuntimeError('Inspect original file selection before continuing')
