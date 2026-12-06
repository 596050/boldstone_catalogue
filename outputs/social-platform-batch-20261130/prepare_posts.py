"""Freeze five original-photo posts and authorize only Google and LinkedIn."""
from pathlib import Path
import json,sys,sqlite3,hashlib
from html.parser import HTMLParser

class JSONLDScripts(HTMLParser):
 def __init__(self, text):
  super().__init__();self.documents=[];self.collect=False;self.parts=[];self.feed(text)
 def handle_starttag(self, tag, attrs):
  if tag=='script':self.collect=dict(attrs).get('type')=='application/ld+json';self.parts=[]
 def handle_data(self, data):
  if self.collect:self.parts.append(data)
 def handle_endtag(self, tag):
  if tag=='script' and self.collect:self.documents.append(''.join(self.parts));self.collect=False
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];sys.path.insert(0,str(ROOT/'social-publisher'))
from common import atomic_json,digest,utc
from settings import Settings
COPY=json.loads((OUT/'copy.json').read_text())

settings=Settings();rows=json.loads((OUT/'selected-products.json').read_text());assert {r['catalogue_id'] for r in rows}==set(COPY)
db=sqlite3.connect((ROOT/'social-publisher/state/outbox.sqlite3').as_uri()+'?mode=ro',uri=True)
posts=[];publishing=[];drafts=[];verified=[]
for row in rows:
 pid=row['catalogue_id'];assert row['photo']['primary_eligible'] and not row['photo']['withheld_reasons']
 assert not db.execute('select id from jobs where post_key=?',(pid,)).fetchone()
 assert not db.execute("select id from jobs where lower(json_extract(payload,'$.caption')) like ?",('%'+row['title'].lower()+'%',)).fetchone()
 page=OUT/(pid+'-product.html');raw=page.read_bytes();scripts=JSONLDScripts(raw.decode('utf-8')).documents;products=[]
 for script in scripts:
  try:product=json.loads(script)
  except ValueError:continue
  if product.get('@type')=='Product':products.append(product)
 assert len(products)==1;product=products[0];offer=product['offers']
 assert product['name'].removesuffix(' — boldstone')==row['title'] and float(offer['price'])==row['price_gbp'] and offer['priceCurrency']=='GBP' and offer['sku']==row['sku'] and offer['url']==row['website_url']
 verified.append({'catalogue_id':pid,'status':200,'title':row['title'],'price_gbp':row['price_gbp'],'website_url':row['website_url'],'page_sha256':digest(raw),'verified_utc':utc()})
 path=Path(row['delivery_media_path']);sha=digest(path.read_bytes());assert sha==row['delivery_sha256'] and path.stat().st_size<5000000
 assert digest(Path(row['original_media_path']).read_bytes())==row['original_sha256']
 opening,description,alt=COPY[pid];dimensions=row['fields']['Dimensions / depth'].split('; four-panel arrangement',1)[0]
 unit='Designed by Sally Price for Boldstone. Sold as one individual relief.'
 size=dimensions.replace('; approximately ', ', approximately ').replace('; ', ', ')
 if size[:1].isdigit():size='The panel measures '+size
 common=row['title']+'\n\n'+opening+' '+description+'\n\n'+size+'. '+row['fields']['Material / finish'].rstrip('.')+'. '+unit
 url=row['website_url'];captions={
  'facebook':common+'\n\nView the relief through the product tag or on the Boldstone website.\n'+url+'\n\n#Boldstone #SallyPrice #WallSculpture',
  'threads':row['title']+'\n\n'+opening+' '+description+'\n\n'+url,
  'linkedin':common+'\n\nView the relief and its specifications on the Boldstone website.\n'+url+'\n\n#WallSculpture #InteriorDesign #SallyPrice',
  'google_business_profile':common+'\n\nUse the Buy button for the individual sculpture.'}
 captions['instagram']=captions['facebook']
 assert len(captions['threads'])<=500 and len(captions['instagram'])<2200 and len(captions['google_business_profile'])<1500
 base={'post_key':pid,'catalogue_id':pid,'sku':row['sku'],'title':row['title'],'media_path':str(path.resolve()),'sha256':sha,'alt_text':alt}
 publishing.append({**base,'targets':{'sally_linkedin':{'caption':captions['linkedin'],'purchase_url':url},'boldstone_google_business_profile':{'caption':captions['google_business_profile'],'purchase_url':url,'button_label':'Buy'}}})
 tag={'name':row['title'],'price_text':'£'+format(row['price_gbp'],'.2f')}
 drafts.append({**base,'targets':{'boldstone_facebook':{'caption':captions['facebook'],'purchase_url':url,'product_tag':tag},'boldstone_threads':{'caption':captions['threads'],'purchase_url':url}}})
 posts.append({**base,'media_sha256':sha,'price_gbp':row['price_gbp'],'website_url':url,'commerce_variant_id':row['commerce_variant_id'],'dimensions':dimensions,'captions':captions,'opening':opening,'description':description,'original_media_path':row['original_media_path'],'original_sha256':row['original_sha256']})
for filename,batch,authorized,content in [('publish-manifest.json','component-sculptures-20261130',True,publishing),('combined-draft-manifest.json','component-sculptures-combined-drafts-20261130',False,drafts)]:
 manifest={'schema_version':1,'batch_id':batch,'publish_authorized':authorized,'posts':content};path=OUT/filename
 if path.exists():assert json.loads(path.read_text())==manifest
 else:atomic_json(path,manifest)
 assert len((settings if authorized else Settings(OUT/'draft-config/profiles.json')).jobs(path,require_authorized=authorized))==10
atomic_json(OUT/'posts.json',{'batch_id':'component-sculptures-20261130','posts':posts})
atomic_json(OUT/'website-verification.json',verified)
atomic_json(OUT/'authorization.json',{'utc':utc(),'instruction':'Repeat the five Google and LinkedIn publications and prepare Facebook, Instagram and Threads drafts. Also try to publish more to Archilovers.','background_instruction':'All browser work remains in background tabs and must not steal user focus.','batch':'Five fresh catalogue sculptures with original photographs in a feed-compatible aspect ratio; exclude recorded previous batches.','authorized_publication_profiles':['sally_linkedin','boldstone_google_business_profile'],'prepare_only_profiles':['boldstone_facebook','boldstone_instagram','boldstone_threads'],'archilovers_authorized_separately':True})
print(json.dumps({'sculptures':len(posts),'publish_targets':10,'draft_composers':10,'threads_lengths':[len(p['captions']['threads']) for p in posts]},ensure_ascii=False))
