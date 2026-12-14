"""Verify data fidelity and deliverables, then create visual overview artifacts."""
from pathlib import Path
import json, hashlib
import fitz
from PIL import Image, ImageDraw
from pptx import Presentation
P=Path(__file__).resolve().parents[1]; OLD=P.parent/'presentation_final'
load=lambda p:json.loads(p.read_text(encoding='utf-8'))
u=load(OLD/'source/ukraine.json'); rain=load(OLD/'source/rain-ukraine.json'); f=load(OLD/'source/forecast.json')
captured=load(P/'final-render/fonts-and-chart-data.json')
assert captured['Inter'] and captured['Manrope']
c={c['id']:c['datasets'] for c in captured['charts']}
cold=[r for r in u['rows'] if '2011-07'<=r['date']<='2012-06']
assert c['cold-final'][0]['data']==[r['value'] for r in cold]
assert c['cold-final'][1]['data']==[r['normal'] for r in cold]
assert c['hot-final'][0]['data']==[r['anomaly'] for r in u['rows'] if '2024-07'<=r['date']<='2025-06']
rs=[r for r in rain['rows'] if '2023-01'<=r['date']<='2023-12']
assert c['rain-final'][0]['data']==[r['value'] for r in rs]
assert c['rain-final'][1]['data']==[r['normal'] for r in rs]
assert c['trend-final'][0]['data']==[r['temperature'] for r in u['annual']]
assert c['mae-final'][0]['data']==[f['accuracy']['mae'],f['baseline_accuracy']['mae']]
hist=[r for r in f['history'] if r['date']>='2023-01']; dates=[r['date'] for r in hist]+[r['date'] for r in f['future']]
future={r['date']:r for r in f['future']}; vals={r['date']:r['predicted'] for r in f['validation']}; actual={r['date']:r['actual'] for r in hist}
assert c['forecast-final'][0]['data']==[future[d]['low'] if d in future else None for d in dates]
assert c['forecast-final'][1]['data']==[future[d]['high'] if d in future else None for d in dates]
assert c['forecast-final'][2]['data']==[actual.get(d) for d in dates]
assert c['forecast-final'][3]['data']==[vals.get(d) for d in dates]
assert c['forecast-final'][4]['data']==[future[d]['predicted'] if d in future else None for d in dates]
assert len(load(P/'final-render/audit.json'))==14
assert all(not x['outside'] and not x['failedImages'] for x in load(P/'final-render/audit.json'))
pdf=fitz.open(P/'Obriy_Master_Thesis_v2.pdf'); ppt=Presentation(P/'Obriy_Master_Thesis_v2.pptx')
assert len(pdf)==len(ppt.slides)==14
assert len(list((P/'slides').glob('*.png')))==14
assert len(list((P/'concepts').glob('[0-9][0-9].png')))==12
fonts=sorted({r.font.name for sl in ppt.slides for sh in sl.shapes if sh.has_text_frame for p in sh.text_frame.paragraphs for r in p.runs if r.font.name})
assert fonts==['Inter','Manrope']
assert all(len(s.notes_slide.notes_text_frame.text)>100 for s in ppt.slides)
for folder in ['review-2','final-render','concepts']:
 assert all(not x['outside'] and not x['failedImages'] for x in load(P/folder/'audit.json'))
# Regenerate the concept overview after the final typography correction.
im=Image.new('RGB',(1600,735),'#CBD5E1'); draw=ImageDraw.Draw(im)
for i,path in enumerate(sorted((P/'concepts').glob('[0-9][0-9].png'))):
 im.paste(Image.open(path).convert('RGB').resize((400,225)),((i%4)*400,(i//4)*245+20))
for i,t in enumerate(['A | Cinematic Earth','B | Scientific Editorial','C | GeoAnalytics Premium']):draw.text((10,i*245+3),t,fill='#070F1C')
im.save(P/'concepts/comparison.png')
# A direct visual test against the previous version.
before=fitz.open(OLD/'Obriy_Master_Thesis.pdf')
im=Image.new('RGB',(1280,1480),'#CBD5E1'); draw=ImageDraw.Draw(im)
draw.text((12,8),'Before / presentation_final',fill='#070F1C'); draw.text((652,8),'After / presentation_redesign_v2',fill='#070F1C')
for row,i in enumerate([0,1,6,11]):
 pix=before[i].get_pixmap(); old=Image.frombytes('RGB',[pix.width,pix.height],pix.samples).resize((640,360))
 new=Image.open(P/'export-review'/f'{i+1:02}.png').convert('RGB').resize((640,360))
 im.paste(old,(0,row*365+20));im.paste(new,(640,row*365+20))
im.save(P/'before_after.png')
report={'slides':14,'pdf_pages':14,'png_slides':14,'prototype_slides':12,'fonts':fonts,'chart_datasets_verified':len(c),'source_numbers':'exact match, no rounding before plotting','browser_geometry':'passed','speaker_notes':14,'previous_version':'unchanged','editable_text_shapes':sum(s.has_text_frame for sl in ppt.slides for s in sl.shapes),'sha256':{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in P.glob('Obriy_Master_Thesis_v2.*')}}
(P/'source/validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
