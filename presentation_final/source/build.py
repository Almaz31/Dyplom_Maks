"""Build the evidence-based Obriy deck with Presenton's HTML exporter.

The user explicitly requests local source and deliverables, so retain/download
those artifacts in presentation_final in addition to the service's links.
"""
from pathlib import Path
import sys, json, subprocess, html, urllib.request, zipfile, io, shutil
from pptx import Presentation
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'presentation_final'; SRC=OUT/'source'
HELPER=ROOT/'.agents/skills/presenton/scripts/presenton_artifacts.py'
def command(*args):
    r=subprocess.run([sys.executable,'-X','utf8',str(HELPER),*args],capture_output=True,text=True,encoding='utf-8')
    print(r.stderr,flush=True)
    if r.returncode: raise RuntimeError(r.stdout+r.stderr)
    return r.stdout.strip()
urls=json.loads((SRC/'assets.json').read_text(encoding='utf-8')) if (SRC/'assets.json').exists() else {}
# A crop of the genuine product screenshot, retaining the globe controls.
Image.open(OUT/'screenshots/globe-europe.png').crop((680,0,1416,549)).save(OUT/'screenshots/globe-focus.png')
def upload(path):
    key=str(path.relative_to(OUT))
    if key not in urls:
        urls[key]=command('upload-image','--file',str(path)).splitlines()[-1]
        (SRC/'assets.json').write_text(json.dumps(urls,indent=2),encoding='utf-8')
    return urls[key]
def img(name,x,y,w,h,folder='screenshots'):
    return f'<img src="{upload(OUT/folder/name)}" alt="{html.escape(name)}" class="absolute left-[{x}px] top-[{y}px] w-[{w}px] h-[{h}px] object-contain"/>'
def txt(s,x,y,w,size=26,color='202E35',bold=False):
    return f'<div class="absolute left-[{x}px] top-[{y}px] w-[{w}px] text-[{size}px] leading-[1.2] text-[#{color}] '+('font-bold' if bold else 'font-normal')+'">'+html.escape(s).replace('\n','<br/>')+'</div>'
slides=[]; notes=json.loads((SRC/'content.json').read_text(encoding='utf-8'))
def add(body,bg='F5F2EB'):
    i=len(slides); slides.append(f'<section class="relative h-[720px] w-[1280px] overflow-hidden bg-[#{bg}] font-[Arial]" data-speaker-note="{html.escape(notes[i]["speech"],quote=True)}">{body}</section>')
def head(kicker,title,num):
    return txt(kicker.upper(),52,30,1100,15,'477463',True)+txt(title,52,72,1176,42,bold=True)+txt(f'{num:02}',1184,665,48,16,'65777A')
def foot(s): return txt(s,52,668,1110,14,'65777A')

# Reconstruct the first three slides from their original editable shapes.
old=Presentation(ROOT/'docs/presentation/Обрій — від події до доказу.pptx')
for i in range(3):
    body=''
    for j,sh in enumerate(old.slides[i].shapes):
        x=round(sh.left/old.slide_width*1280); y=round(sh.top/old.slide_height*720)
        w=round(sh.width/old.slide_width*1280); h=round(sh.height/old.slide_height*720)
        if sh.shape_type==13:
            path=SRC/f'original-photo-{i}-{j}.{sh.image.ext}'; path.write_bytes(sh.image.blob)
            body+=img(path.name,x,y,w,h,'source')
        elif sh.has_text_frame and sh.text:
            parts=[]
            for p in sh.text_frame.paragraphs:
                e=p._p.find('{http://schemas.openxmlformats.org/drawingml/2006/main}pPr/{http://schemas.openxmlformats.org/drawingml/2006/main}defRPr')
                size=round(int(e.get('sz','1800'))/100*96/72) if e is not None else 24
                col=e.find('.//{http://schemas.openxmlformats.org/drawingml/2006/main}srgbClr') if e is not None else None
                color=col.get('val') if col is not None else '202E35'
                val=p.text.replace('КУРСОВА РОБОТА','МАГІСТЕРСЬКА РОБОТА')
                parts.append(f'<p class="m-0 mb-[10px] text-[{size}px] leading-[1.16] text-[#{color}] '+('font-bold' if e is not None and e.get('b')=='1' else '')+'">'+html.escape(val).replace('\v','<br/>')+'</p>')
            body+=f'<div class="absolute left-[{x}px] top-[{y}px] w-[{w}px]">'+''.join(parts)+'</div>'
        elif sh.shape_type==1:
            color=str(sh.fill.fore_color.rgb)
            body+=f'<div class="absolute left-[{x}px] top-[{y}px] w-[{w}px] h-[{h}px] bg-[#{color}]"></div>'
    bg='202E35' if i==0 else 'F5F2EB'; add(body,bg)

add(txt('ВІД ПРОБЛЕМИ ДО РІШЕННЯ',52,32,1000,15,'A8CCBC',True)+img('globe-focus.png',364,42,910,650)+txt('Обрій.\nПодії стають\nвидимими.',52,135,360,46,'F5F2EB',True)+txt('6 221',52,361,330,70,'E8AE6D',True)+txt('унікальна подія\n29 864 геолокації\n2000–2018',52,453,330,26,'F5F2EB')+txt('GDIS / EM-DAT · Маркери позначають адміністративні території подій, а не точні епіцентри.',52,677,1160,14,'B1C8CB'),'0D2C38')

add(head('Можливості системи','Географія, історія та перевірка в одному просторі',5)+img('globe-europe.png',52,155,716,350)+img('rain-chart-0.png',790,177,438,160)+img('forecast-chart-1.png',790,366,438,160)+txt('Глобус і каталог подій',52,540,700,26,bold=True)+txt('Фільтри за роком і типом · вибір маркера · обертання',52,583,710,20,'65777A')+txt('Погодні аномалії → прогноз → контроль',790,565,440,22,'477463',True)+foot('Реальні екрани: GDIS та аналітичний центр. Повні оригінали — у screenshots/.'))

add(head('Шлях користувача','Питання → вибір → аналіз → висновок',6)+img('cold-chart-0.png',52,240,1176,354)+txt('01  Джерело й територія',52,165,390,23,'477463',True)+txt('02  Період і норма',455,165,350,23,'477463',True)+txt('03  Метод та інтерпретація',835,165,390,23,'477463',True)+txt('Приклад: Україна · NASA POWER · липень 2011 — червень 2012',52,618,1176,24,bold=True)+foot('Температура — середня за місяць; норма — відповідний календарний місяць 1991–2020.'))

u=json.loads((SRC/'ukraine.json').read_text(encoding='utf-8')); f=json.loads((SRC/'forecast.json').read_text(encoding='utf-8'))
def case(kicker,title,metric,context,name,num,conclusion):
    add(head(kicker,title,num)+txt(metric,52,148,510,72,'C74E28',True)+txt(context,590,159,638,25,'65777A')+img(name,52,273,1176,354)+foot(conclusion))
case('Аномалія холоду','Лютий 2012: холод поза звичним сезонним ходом','−6,86 °C','Факт −10,46 °C\nНорма лютого −3,60 °C','cold-chart-1.png',7,'Україна · індекс сітки NASA POWER / MERRA-2 · база 1991–2020 · 30 лютневих значень.')
case('Аномалія тепла','Січень 2025: на 5,48 °C тепліше за норму','+5,48 °C','Факт +0,40 °C\nНорма січня −5,08 °C','hot-chart-1.png',8,'Україна · той самий індекс і база · місячне середнє, а не добовий температурний рекорд.')
case('Незвичні опади','Листопад 2023: у 2,38 раза більше опадів','104,23 мм','Історична норма 43,83 мм\nПеревищення +137,8%','rain-chart-0.png',9,'Україна · NASA POWER / MERRA-2 · база 1991–2020 · підвищена місячна сума не доводить повінь.')
case('Історична тенденція','26 років: стійкий напрям потепління','+0,762 °C','За десятиліття · 2000–2025\nR² = 0,529 · 26 повних років','history-chart-0.png',10,'Лінійна регресія річних температур, зважених за днями. Висновок стосується індексу й інтервалу.')

add(head('Прогнозування','Продовжити ряд — і позначити невизначеність',11)+txt('ARIMA(1,1,0) з дрейфом',52,150,1120,29,'477463',True)+txt('Сезонний профіль оцінюється за навчальними даними.',52,195,1120,23,'65777A')+img('forecast-chart-0.png',52,263,1176,354)+foot('Майбутній ряд: 2026-01–2026-12. Емпіричний діапазон — без гарантії каліброваного покриття.'))
mae=f['accuracy']['mae']; naive=f['baseline_accuracy']['mae']; improvement=100*(naive-mae)/naive
add(head('Перевірка прогнозу','Чи краща модель за простий сезонний орієнтир?',12)+txt(f'{mae:.3f} °C'.replace('.',','),52,148,375,56,'477463',True)+txt('MAE · ARIMA',52,216,375,23)+txt(f'{naive:.3f} °C'.replace('.',','),470,148,375,56,'A87947',True)+txt('MAE · сезонний наївний',470,216,400,23)+txt(f'−{improvement:.2f}%'.replace('.',','),938,148,300,56,'477463',True)+txt('Менша MAE',938,216,300,23)+img('forecast-chart-1.png',52,280,1176,354)+foot('Навчання: 2000–2023. Контроль: 2024–2025, 24 місяці. Одна перевірка не гарантує переваги надалі.'))

add(head('Практична цінність','Працюючий прототип. Наступний крок — сервіс.',13)+img('globe-asia.png',52,156,735,395)+txt('Уже працює',826,165,390,27,'477463',True)+txt('Імпорт і перевірка даних\nГеографічне дослідження\nНорма, аномалії та тренди\nПрогноз і контроль\nЕкспорт із метаданими',826,216,390,24)+txt('Далі',826,427,390,27,'C74E28',True)+txt('Оновлення знімків\nКілька контрольних вікон\nПеревірка інтервалів',826,477,390,23)+txt('Відтворювані результати для конкретного питання.',52,592,1176,30,bold=True)+foot('Історична небезпека — відносний індикатор, не персональний ризик і не передбачення катастроф.'))

add(txt('ОБРІЙ',52,45,1176,80,'F5F2EB',True)+txt('Від події до доказу',52,143,1176,36,'F5F2EB')+img('globe-europe.png',394,218,850,382)+txt('Дані\n↓\nАналіз\n↓\nОбґрунтований\nвисновок',52,252,380,31,'A8CCBC',True)+txt('Дякую за увагу',52,635,1176,32,'F5F2EB'),'202E35')

doc='<!doctype html><html lang="uk"><head><meta charset="utf-8"><script src="https://cdn.tailwindcss.com"></script></head><body class="m-0 p-0"><main id="presentation-slides-wrapper" class="m-0 w-[1280px] p-0">'+''.join(slides)+'</main></body></html>'
(SRC/'presentation.html').write_text(doc,encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(HELPER.parent/'validate_html.py'),str(SRC/'presentation.html')],check=True)
if '--export' in sys.argv:
    temp=Path(command('create-temp'))
    try:
        target=temp/'presentation.html'; target.write_text(doc,encoding='utf-8')
        results={}
        for fmt in ['pptx','pdf','png']:
            r=json.loads(command('export','--html',str(target),'--format',fmt,'--title','Obriy Master Thesis','--json'))
            results[fmt]=r; (SRC/'exports.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
            data=urllib.request.urlopen(r['url'],timeout=180).read()
            if fmt=='png':
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    files=sorted(n for n in z.namelist() if n.lower().endswith('.png'))
                    (OUT/'slides').mkdir(exist_ok=True)
                    for i,n in enumerate(files): (OUT/'slides'/f'{i+1:02}.png').write_bytes(z.read(n))
            else: (OUT/f'Obriy_Master_Thesis.{fmt}').write_bytes(data)
        results['preview']=command('create-preview','--id',str(results['pptx']['id']))
        results['fonts']=command('list-fonts','--html',str(target))
        (SRC/'exports.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps(results,ensure_ascii=False),flush=True)
    finally: command('cleanup-temp','--path',str(temp))
