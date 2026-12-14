from pathlib import Path
import urllib.request, urllib.parse, json, re, html
P=Path(__file__).resolve().parents[1]
UA={'User-Agent':'ObriyPresentation/1.0 (educational presentation; image provenance research)'}
def get(url):return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60).read()
nasa='https://science.nasa.gov/earth/earth-observatory/canals-in-ukraine-are-drying-up-151622/'
t=get(nasa).decode()
urls=sorted(set(html.unescape(s) for s in re.findall(r'https[^\s"<>]+\.(?:jpg|png|tif)(?:\?[^\s"<>]*)?',t)))
print('NASA IMAGES\n'+'\n'.join(u for u in urls if any(k in u.lower() for k in ['kakh','ukrai','dnipro','canal'])),flush=True)
(P/'source/nasa-image-candidates.json').write_text(json.dumps(urls,indent=2))
q={'action':'query','format':'json','generator':'search','gsrsearch':'Kherson flood 2023','gsrnamespace':6,'gsrlimit':40,'prop':'imageinfo','iiprop':'url|size|extmetadata'}
try:
 d=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(q)))
 (P/'source/commons-image-candidates.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
 for p in d.get('query',{}).get('pages',{}).values():
  info=p.get('imageinfo',[{}])[0]
  print(p['title'],info.get('width'),info.get('height'),info.get('url'),flush=True)
except Exception as e: print('Commons:',e)
