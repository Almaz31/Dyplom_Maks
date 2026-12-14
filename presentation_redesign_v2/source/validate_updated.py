from pathlib import Path
import json,hashlib
from PIL import Image
from pptx import Presentation
import fitz
P=Path(__file__).resolve().parents[1]
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
new=load(P/'final-render-updated/fonts-and-chart-data.json')
old=load(P/'final-render/fonts-and-chart-data.json')
assert new['Oswald'] and new['IBMPlexSans']
assert {c['id']:[d['data'] for d in c['datasets']] for c in new['charts']}=={c['id']:[d['data'] for d in c['datasets']] for c in old['charts']}
assert all(not x['outside'] and not x['failedImages'] for x in load(P/'final-render-updated/audit.json'))
pdf=fitz.open(P/'Obriy_Master_Thesis_v2_updated.pdf');ppt=Presentation(P/'Obriy_Master_Thesis_v2_updated.pptx')
assert len(pdf)==len(ppt.slides)==14
fonts=sorted({r.font.name for sl in ppt.slides for sh in sl.shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs if r.font.name})
assert fonts==['IBM Plex Sans','Oswald'],fonts
footer_text=[]
for i,sl in enumerate(ppt.slides):
 for sh in sl.shapes:
  if sh.has_text_frame and sh.text.strip() and sh.top/ppt.slide_height*720>=670:footer_text.append((i+1,sh.text))
assert not footer_text,footer_text
assert any('NASA POWER' in sl.notes_slide.notes_text_frame.text for sl in ppt.slides)
assert 'CC BY 4.0' in ppt.slides[1].notes_slide.notes_text_frame.text
assert all(Image.open(p).size==(3840,2160) for p in (P/'slides_updated').glob('*.png'))
assert len(list((P/'slides_updated').glob('*.png')))==14
o=Image.new('RGB',(2560,1440),'#CBD5E1')
for i,p in enumerate(sorted((P/'slides_updated').glob('*.png'))):o.paste(Image.open(p).convert('RGB').resize((640,360)),((i%4)*640,(i//4)*360))
o.save(P/'preview_updated.png')
(P/'export-review-updated').mkdir(exist_ok=True)
for i,pg in enumerate(pdf):pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(str(P/'export-review-updated'/f'{i+1:02}.png'))
report={'slides':14,'fonts':fonts,'footer_text_elements':0,'chart_values':'identical to previous verified export','png_pixels':[3840,2160],'sources_and_methods':'retained in speaker notes','photo_sources':load(P/'source/photo-provenance.json'),'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in P.glob('*_updated.p*')}}
(P/'source/validation_updated.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print({k:v for k,v in report.items() if k not in ['photo_sources','sha256']})
