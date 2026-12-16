from pathlib import Path
import json, copy
from pptx import Presentation
from pptx.util import Pt
from pptx.dml.color import RGBColor
import qrcode
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'presentation_redesign_v2'; SRC=OUT/'source'
URL='https://supply-bacon-locate-deaf.trycloudflare.com'
qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=16,border=4)
qr.add_data(URL); qr.make(fit=True); qr.make_image(fill_color='black',back_color='white').save(OUT/'assets/site-qr.png')
p=Presentation(OUT/'Obriy_Master_Thesis_7min_no_labels.pptx')
PX=9525

def remove(s): s._element.getparent().remove(s._element)
def textbox(slide,txt,x,y,w,h,size=24,color='F1F5F9',font='IBM Plex Sans'):
 box=slide.shapes.add_textbox(x*PX,y*PX,w*PX,h*PX)
 tf=box.text_frame; tf.word_wrap=True
 tf.margin_left=tf.margin_right=tf.margin_top=tf.margin_bottom=0
 for i,line in enumerate(txt.split('\n')):
  para=tf.paragraphs[0] if i==0 else tf.add_paragraph()
  para.text=line; para.font.name=font; para.font.size=Pt(size*.75); para.font.color.rgb=RGBColor.from_string(color)
 return box
slide=p.slides[3]
for shape in list(slide.shapes): remove(shape)
textbox(slide,'Катастрофи\nв Україні.',48,91,470,158,64,font='Oswald')
textbox(slide,'81',48,327,420,113,100,'2DD4BF','Oswald')
textbox(slide,'унікальна подія',52,449,425,40,28)
textbox(slide,'EM-DAT · 2000–2025',52,510,425,38,24,'A6BAD1')
textbox(slide,'68 із визначеною областю\n13 без визначеної області',52,572,425,75,23,'A6BAD1')
slide.shapes.add_picture(str(OUT/'assets/ukraine-disasters.png'),510*PX,189*PX,width=740*PX)
textbox(slide,'Розподіл подій за областями',534,137,690,40,27)
textbox(slide,'Одна подія може стосуватися кількох областей.',526,605,700,54,20,'A6BAD1')
# Original slide 11: accuracy comparison. Remove its relationship as well.
sid=p.slides._sldIdLst[10]; p.part.drop_rel(sid.rId); p.slides._sldIdLst.remove(sid)
slide=p.slides[-1]
for shape in list(slide.shapes):
 if shape.shape_type==13: remove(shape)
# Keep existing typography on the left; place QR in its own clear white field.
slide.shapes.add_picture(str(OUT/'assets/site-qr.png'),790*PX,204*PX,width=420*PX,height=420*PX)
textbox(slide,'Відкрити сайт «Обрій»',780,142,460,50,32,'2DD4BF','Oswald')
# Use updated speech and preserve source credits from the earlier notes.
rows=json.loads((SRC/'speech_7min.json').read_text(encoding='utf-8'))
if len(rows)==13: rows.pop(10)
rows[3]['title']='Катастрофи в Україні'
rows[3]['speech']='Перший рівень застосунку — географія катастроф в Україні. Карта показує розподіл подій за областями за даними EM-DAT за 2000–2025 роки. У використаному каталозі є 81 унікальна подія: 68 мають визначену область, для 13 область не вказана. Одна подія може стосуватися кількох областей, тому сума обласних значень не дорівнює кількості унікальних катастроф. Обравши область, користувач може дослідити типи подій та відомі наслідки. Це історичний каталог, який не охоплює всі надзвичайні ситуації й не визначає персональний ризик.'
rows[-1]['speech']='«Обрій» поєднує просторовий огляд катастроф в Україні з перевірюваним аналізом погодних рядів. На екрані — QR-код для переходу до застосунку. Ви можете відсканувати код і відкрити сайт на власному пристрої через інтернет, щоб дослідити його можливості. Дякую за увагу! Готовий відповісти на запитання.'
for sl,row in zip(p.slides,rows):
 old=sl.notes_slide.notes_text_frame.text
 credits=old[old.find('Джерела та методичні примітки:'):] if 'Джерела та методичні примітки:' in old else ''
 if sl == p.slides[3]: credits='Джерело: локальний каталог EM-DAT 2000–2025, 81 подія; 13 без визначеної області. Карта — знімок інтерфейсу Обрій, geoBoundaries / OpenStreetMap / Wambacher, ODbL.'
 sl.notes_slide.notes_text_frame.text=row['speech']+'\n\n'+credits
p.save(OUT/'Obriy_Master_Thesis_12slides_UA_PUBLIC.pptx')
(SRC/'speech_12slides.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
# Keep the active speech and its generated formats synchronized.
# Original 13-slide speech source is preserved for historical exports.
build=SRC/'build_speech.py'
s=build.read_text(encoding='utf-8').replace('len(rows) == 13 and sum(row["seconds"] for row in rows) == 420','len(rows) == 12 and sum(row["seconds"] for row in rows) == 375').replace('приблизно на 7 хвилин · 13 слайдів','приблизно на 6–7 хвилин · 12 слайдів')
build.write_text(s,encoding='utf-8')
(SRC/'site-access.json').write_text(json.dumps({'url':URL,'status':'Public HTTPS: root HTTP 200 and /api/health ok verified','qr':'assets/site-qr.png','public_tunnel':'Active existing cloudflared tunnel; keep this computer and tunnel running'},ensure_ascii=False,indent=2),encoding='utf-8')
print('Saved 12-slide deck; Public HTTPS QR:',URL)
