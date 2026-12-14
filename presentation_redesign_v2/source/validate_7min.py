from pathlib import Path
import json,hashlib
from PIL import Image
from pptx import Presentation
import fitz
P=Path(__file__).resolve().parents[1]
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
new=load(P/'final-render-7min/fonts-and-chart-data.json')
old=load(P/'final-render-updated/fonts-and-chart-data.json')
assert new['Oswald'] and new['IBMPlexSans']
assert {c['id']:[d['data'] for d in c['datasets']] for c in new['charts']}=={c['id']:[d['data'] for d in c['datasets']] for c in old['charts']}
assert all(not x['outside'] and not x['failedImages'] for x in load(P/'final-render-7min/audit.json'))
pdf=fitz.open(P/'Obriy_Master_Thesis_7min.pdf');ppt=Presentation(P/'Obriy_Master_Thesis_7min.pptx')
assert len(pdf)==len(ppt.slides)==13
fonts=sorted({r.font.name for sl in ppt.slides for sh in sl.shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs if r.font.name})
assert fonts==['IBM Plex Sans','Oswald'],fonts
footer_text=[]
for i,sl in enumerate(ppt.slides):
 for sh in sl.shapes:
  if sh.has_text_frame and sh.text.strip() and sh.top/ppt.slide_height*720>=670:footer_text.append((i+1,sh.text))
assert not footer_text,footer_text
assert any('NASA POWER' in sl.notes_slide.notes_text_frame.text for sl in ppt.slides)
assert 'CC BY 4.0' in ppt.slides[1].notes_slide.notes_text_frame.text
assert all(Image.open(p).size==(3840,2160) for p in (P/'slides_7min').glob('*.png'))
assert len(list((P/'slides_7min').glob('*.png')))==13
o=Image.new('RGB',(2560,1440),'#CBD5E1')
for i,p in enumerate(sorted((P/'slides_7min').glob('*.png'))):o.paste(Image.open(p).convert('RGB').resize((640,360)),((i%4)*640,(i//4)*360))
o.save(P/'preview_7min.png')
(P/'export-review-7min').mkdir(exist_ok=True)
for i,pg in enumerate(pdf):pg.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(str(P/'export-review-7min'/f'{i+1:02}.png'))
report={'slides':13,'fonts':fonts,'footer_text_elements':0,'chart_values':'identical to previous verified export','png_pixels':[3840,2160],'sources_and_methods':'retained in speaker notes','photo_sources':load(P/'source/photo-provenance.json'),'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in P.glob('*_7min.p*')}}
(P/'source/validation_7min.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print({k:v for k,v in report.items() if k not in ['photo_sources','sha256']})

assert not any('Досліджувати. Пояснювати.' in sh.text for sl in ppt.slides for sh in sl.shapes if sh.has_text_frame)
speech=load(P/'source/speech_7min.json')
assert len(speech)==13 and sum(r['seconds'] for r in speech)==420
assert all(sum(1024<=ord(c)<=1279 for c in r['speech'])>50 for r in speech)
# The explanatory speech can be revised independently of presentation notes.
assert (P/'Speech_7min_UA.md').exists() and (P/'Speech_7min_UA.docx').exists()
print('Speech:',sum(len(r['speech'].split()) for r in speech),'words; timing: 420 seconds; deleted slide absent')
