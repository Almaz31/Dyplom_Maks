"""Retain official TrueType fonts for accurate local PowerPoint rendering."""
from pathlib import Path
import re,urllib.request,json
P=Path(__file__).resolve().parents[1]/'fonts';P.mkdir(exist_ok=True)
manifest=[]
for family,slug in [('Oswald','oswald'),('IBM Plex Sans','ibmplexsans')]:
 url='https://fonts.googleapis.com/css2?family='+family.replace(' ','+')+':wght@400;500;600;700&display=swap'
 css=urllib.request.urlopen(url).read().decode()
 for block in re.findall(r'@font-face\s*\{([^}]+)\}',css):
  weight=re.search(r'font-weight:\s*(\d+)',block).group(1)
  src=re.search(r'url\(([^)]+\.ttf)\)',block).group(1)
  name=family.replace(' ','')+'-'+weight+'.ttf'
  (P/name).write_bytes(urllib.request.urlopen(src).read())
  manifest.append(dict(family=family,weight=weight,file=name,url=src))
 license_url=f'https://raw.githubusercontent.com/google/fonts/main/ofl/{slug}/OFL.txt'
 (P/(slug+'-OFL.txt')).write_bytes(urllib.request.urlopen(license_url).read())
(P/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
print('Downloaded',len(manifest),'official TTF font files')
