from pathlib import Path
import urllib.request,urllib.parse,json
from PIL import Image
P=Path(__file__).resolve().parents[1]
UA={'User-Agent':'ObriyPresentation/1.0 (educational image provenance)'}
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
page='File:Kherson after the destruction of Kakhovka Hydroelectric Power Plant, 2023-06-07 (01).jpg'
q={'action':'query','format':'json','titles':page,'prop':'imageinfo','iiprop':'url|size|extmetadata'}
d=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(q)))
info=next(iter(d['query']['pages'].values()))['imageinfo'][0]
items=[('flood-hd.jpg',info['url'],'https://commons.wikimedia.org/wiki/'+urllib.parse.quote(page.replace(' ','_')),info['extmetadata']),
 ('satellite-hd.jpg','https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/151000/151622/ukrainecanals_oli2_2023169_lrg.jpg','https://science.nasa.gov/earth/earth-observatory/canals-in-ukraine-are-drying-up-151622/',{'credit':'NASA Earth Observatory / Landsat 9 OLI-2; 2023-06-18'}),
 ('satellite-before.jpg','https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/151000/151622/ukrainecanal_oli2_2023137_lrg.jpg','https://science.nasa.gov/earth/earth-observatory/canals-in-ukraine-are-drying-up-151622/',{'credit':'NASA Earth Observatory / Landsat 9 OLI-2; 2023-05-17'})]
out=[]
for name,url,page,meta in items:
 p=P/'assets'/name;p.write_bytes(get(url))
 with Image.open(p) as im:size=im.size
 out.append(dict(file=name,url=url,source_page=page,pixels=size,metadata=meta))
 print(name,size,len(p.read_bytes()),flush=True)
(P/'source/photo-provenance.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
