"""An editorial redesign of the Obrii defense; editable native PowerPoint shapes."""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/presentation'
A = OUT / 'revised-assets'
P = Presentation(); P.slide_width = Inches(13.333); P.slide_height = Inches(7.5)
OLD = Presentation(OUT / 'Обрій — оновлена презентація.pptx')
PAPER='F5F2EB'; INK='202E35'; ORANGE='D94F27'; MUTED='637077'; WHITE='FFFFFF'

def rect(s,x,y,w,h,c):
    q=s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    q.fill.solid(); q.fill.fore_color.rgb=RGBColor.from_string(c); q.line.fill.background()
    return q

def txt(s,t,x,y,w,h,size=24,c=INK,bold=False):
    # Keep source metadata in speaker notes instead of visible footnotes.
    if size <= 10:
        s.notes_slide.notes_text_frame.text += '\n' + t
        return
    q=s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf=q.text_frame; tf.word_wrap=True
    tf.margin_left=tf.margin_right=0; tf.margin_top=tf.margin_bottom=0
    for i,line in enumerate(t.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph(); p.text=line
        p.font.name='Aptos'; p.font.size=Pt(size); p.font.bold=bold; p.font.color.rgb=RGBColor.from_string(c)
        p.space_after=Pt(8)
    return q

def slide(label,dark=False):
    s=P.slides.add_slide(P.slide_layouts[6]); s.background.fill.solid()
    s.background.fill.fore_color.rgb=RGBColor.from_string(INK if dark else PAPER)
    return s

def title(s,t): txt(s,t,.55,.92,12.1,1.25,38,INK,True)
def photo(s,path,x,y,w,h,cover=False):
    if cover:
        q=s.shapes.add_picture(str(path), Inches(x), Inches(y),width=Inches(w),height=Inches(h))
        iw,ih=Image.open(path).size; r=iw/ih; target=w/h
        if r>target: q.crop_left=q.crop_right=(1-target/r)/2
        else: q.crop_top=q.crop_bottom=(1-r/target)/2
    else:
        iw,ih=Image.open(path).size; k=min(w/iw,h/ih)
        s.shapes.add_picture(str(path),Inches(x+(w-iw*k)/2),Inches(y+(h-ih*k)/2),width=Inches(iw*k),height=Inches(ih*k))

s=slide('Від події до доказу',True)
txt(s,'КУРСОВА РОБОТА',.65,.48,8,.45,18,PAPER,True)
txt(s,'ОБРІЙ',.55,1.28,8,1.4,86,PAPER,True)
txt(s,'Від події\nдо доказу',.62,3.03,7,2,48,PAPER,True)
txt(s,'Вебзастосунок для аналізу погодних даних\nі статистики надзвичайних ситуацій',.65,5.62,8,1,22,PAPER)
txt(s,'Виконав: Лінник Максим',.65,6.82,8,.4,20,PAPER)
for i,h in enumerate([1.1,1.8,1.4,2.6,2.1,3.4,2.9]): rect(s,9+i*.44,5.7-h,.28,h,ORANGE if i%2==0 else '778C8C')

s=slide('01 / Чому ця тема')
photo(s,A/'flood.jpg',6.6,.86,6.16,5.77,True)
txt(s,'Подія триває мить.\nНаслідки — роками.',.55,1.15,5.7,2,38,INK,True)
txt(s,'Війна зробила тему безпеки\nособисто важливою для мене.',.55,3.65,5.5,1.15,25)
txt(s,'Потрібно бачити зміни,\nпорівнювати періоди\nта розуміти масштаб наслідків.',.55,5.05,5.5,1.35,23,MUTED)
txt(s,'Фото: ДСНС України, 10.06.2023 • CC BY 4.0 • кадровано',6.6,6.7,6.1,.25,9,MUTED)

s=slide('02 / Від спостереження до запитання')
title(s,'Що змінилося — і як це перевірити?')
photo(s,A/'canals.jpg',.55,2.35,6,4.15,True)
for y,n,t,b in [(2.3,'01','Де?','Територія та джерело спостережень'),(3.65,'02','Коли?','Період і база порівняння'),(5,'03','Наскільки?','Показник, метод та його обмеження')]:
    txt(s,n,7,y,.7,.5,24,ORANGE,True); txt(s,t,8,y,4.4,.5,28,INK,True); txt(s,b,8,y+.58,4.6,.75,19,MUTED)
txt(s,'NASA / Landsat 9 • 18.06.2023 • ілюстрація контексту, кадровано',.55,6.65,6.1,.25,9,MUTED)

s=slide('03 / Проблема')
title(s,'Між файлом і висновком — три кроки')
for x,n,t,b in [(.55,'01','Узгодити','Формати, дати\nта одиниці вимірювання'),(4.75,'02','Перевірити','Пропуски, повноту\nта якість спостережень'),(8.95,'03','Пояснити','Розподіл, зміни,\nзв’язки й похибку')]:
    txt(s,n,x,2.45,3,1.2,72,ORANGE,True); rect(s,x,3.95,3.7,.025,INK)
    txt(s,t,x,4.25,3.8,.6,30,INK,True); txt(s,b,x,5.16,3.7,1.2,23,MUTED)

s=slide('04 / Моя мотивація',True)
txt(s,'Моя сфера —\nвеброзробка.',.55,1.3,6,2,47,PAPER,True)
txt(s,'Я перетворив статистичні методи\nна інструмент, з яким можна працювати.',.55,4.2,6,1.6,27,PAPER)
for y,t,b in [(1.55,'ІНТЕРФЕЙС','React + TypeScript'),(3.15,'ОБЧИСЛЕННЯ','Python / FastAPI'),(4.75,'ДАНІ','SQLite')]:
    rect(s,7.5,y,.06,1.1,ORANGE); txt(s,t,7.85,y,4.6,.35,13,'DCA98D',True); txt(s,b,7.85,y+.43,4.6,.7,30,PAPER)

s=slide('05 / Рішення')
title(s,'«Обрій» об’єднує весь шлях аналізу')
photo(s,OUT/'second-datasets-0-1081.png',.55,2.22,7.85,4.43)
txt(s,'Імпорт\n↓\nПеревірка\n↓\nАналіз\n↓\nЕкспорт',9,2.25,3.6,4.5,25,ORANGE,True)

s=slide('06 / Описова статистика')
title(s,'Спершу — зрозуміти розподіл')
photo(s,A/'statistics-1.png',.65,2.15,12,3.18)
for x,t,b in [(.65,'Центр','Середнє та медіана'),(4.85,'Розкид','Дисперсія та σ'),(9,'Положення','Квартилі')]:
    txt(s,t,x,5.55,3.7,.55,26,ORANGE,True); txt(s,b,x,6.13,3.7,.5,20)
txt(s,'NASA POWER • Україна • 2000–2025 • місячні значення після вилучення сезонного профілю',.65,6.7,12,.2,9,MUTED)

s=slide('07 / Часові ряди')
title(s,'Сезонні коливання — ще не тренд')
photo(s,A/'climate-0.png',.55,2.05,12.15,3.35)
txt(s,'1991–2020',.65,5.6,4,.65,35,ORANGE,True)
txt(s,'базовий період NASA',.65,6.3,4,.4,18,MUTED)
txt(s,'Порівнюємо з історичною нормою.\nРозрізняємо сезонність і тривалі зміни.',5.1,5.65,7.5,1.1,25)

s=slide('08 / Кореляція')
title(s,'Температура й опади: слабкий зв’язок')
photo(s,A/'statistics-0.png',.55,2.22,8,4.3)
txt(s,'−0,157',9,2.55,3.8,.9,53,ORANGE,True)
txt(s,'коефіцієнт Пірсона',9,3.57,3.8,.6,20,MUTED)
txt(s,'312 місяців\nПісля вилучення сезонності',9,4.5,3.6,1.1,22)
txt(s,'Кореляція не доводить причинності.',.65,6.58,11,.35,18,INK,True)

s=slide('09 / Перевірка прогнозу')
title(s,'Прогноз має пройти перевірку')
txt(s,'НАВЧАННЯ 2000–2023   →   КОНТРОЛЬ 2024–2025',.65,2.15,12,.4,18,MUTED,True)
for y,t,v,c in [(3,'Сезонний наївний',1.6916755891709585,MUTED),(4.3,'ARIMA(1,1,0)',1.5440794190728013,ORANGE)]:
    txt(s,t,.65,y,4,.5,23,INK,True); rect(s,4.6,y,v*3.5,.56,c); txt(s,f'{v:.3f}'.replace('.',',')+' °C',10.7,y,2,.5,26,c,True)
txt(s,'8,72%',.65,5.65,3,.8,43,ORANGE,True)
txt(s,'менша MAE в цьому експерименті\n24 контрольні місяці • результат окремої перевірки',4.1,5.65,8.5,1,23)
txt(s,'Джерело: docs/reproducible-analysis.json • MAE — середня абсолютна похибка',.65,6.72,12,.2,10,MUTED)

s=slide('10 / Практичний результат')
title(s,'Працюючий прототип. Наступний крок — сервіс.')
for x,head,body,c in [(.65,'УЖЕ ПРАЦЮЄ','Імпорт і контроль якості\nСтатистичні розрахунки\nГрафіки та експорт',INK),(7,'ДАЛІ','Публічне розгортання\nРегулярне оновлення даних\nПеревірка з користувачами',ORANGE)]:
    rect(s,x,2.65,5.65,.045,c); txt(s,head,x,3,5.65,.5,17,c,True); txt(s,body,x,4,5.65,2.2,28)

s=slide('Запитання',True)
txt(s,'Дані → метод →\nобґрунтований\nвисновок.',.6,1.35,11.8,3.4,57,PAPER,True)
rect(s,.65,5.35,1,.08,ORANGE)
txt(s,'«Обрій» — мій досвід поєднання\nвеброзробки та прикладної статистики.',.65,5.7,10,1.1,26,PAPER)

# Preserve the established seven-minute narration and its source attribution.
doc=Document(); doc.add_heading('Обрій — виступ до нової презентації',0)
doc.add_paragraph('12 слайдів • орієнтир 7 хвилин. Перші 6 слайдів — 3:30; решта — 3:30.')
for i,s in enumerate(P.slides):
    speech=OLD.slides[i].notes_slide.notes_text_frame.text
    if i==11:
        speech='Я поєднав актуальну для себе тему, навички веброзробки та статистичні методи в одному застосунку. «Обрій» працює як локальний прототип; наступні кроки — публікація, оновлення даних і перевірка з користувачами. Дякую за увагу. Готовий відповісти на запитання.'
    if i==9:
        speech='Орієнтовно 45 секунд. '+speech+' На цьому слайді показано порівняння MAE окремого відтворюваного експерименту, а не скриншот прогнозного модуля.'
    if i==8:
        speech+=' У відтворюваному експерименті для 312 місяців коефіцієнт Пірсона становить −0,157: лінійний зв’язок слабкий.'
    source_notes=s.notes_slide.notes_text_frame.text
    s.notes_slide.notes_text_frame.text=speech+'\n'+source_notes
    doc.add_heading(f'Слайд {i+1}',1); doc.add_paragraph(speech)
P.save(OUT/'Обрій — від події до доказу.pptx')
doc.save(OUT/'Обрій — виступ до нової презентації.docx')
print('Created 12-slide editorial deck and speaker script.')
