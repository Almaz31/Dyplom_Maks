"""Cinematic Scientific Editorial, authored from verified data (not old layouts)."""
from pathlib import Path
import sys, json, subprocess, html, urllib.request, zipfile, io, re
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'presentation_redesign_v2'; SRC=OUT/'source'
OLD=ROOT/'presentation_final'; HELPER=ROOT/'.agents/skills/presenton/scripts/presenton_artifacts.py'
FONTS=['https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap','https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600;700&display=swap']
load=lambda n:json.loads((OLD/'source'/n).read_text(encoding='utf-8'))
U=load('ukraine.json'); R=load('rain-ukraine.json'); F=load('forecast.json'); NOTES=load('content.json')
NOTES[1]['speech']=NOTES[1]['speech'].replace('На фотографії праворуч','На повноекранній фотографії').replace('Це оригінальне зображення з попередньої презентації; його залишено без заміни.','Це чіткіший оригінал фотографії затопленого Херсона, оприлюднений ДСНС України.')
NOTES[2]['speech']=NOTES[2]['speech'].replace('три запитання праворуч від супутникового зображення','три запитання під парою супутникових знімків')
OLD_URLS=load('assets.json'); ASSETS=json.loads((SRC/'assets.json').read_text()) if (SRC/'assets.json').exists() else {}
def run(*args):
 r=subprocess.run([sys.executable,'-X','utf8',str(HELPER),*args],capture_output=True,text=True,encoding='utf-8')
 print(r.stderr,flush=True)
 if r.returncode:raise RuntimeError(r.stdout+r.stderr)
 return r.stdout.strip()
def asset(name):
 if name=='flood':return asset('flood-hd.jpg')
 if name=='satellite':return asset('satellite-hd.jpg')
 if name.startswith('old:'):return OLD_URLS['screenshots\\'+name[4:]]
 if name not in ASSETS:
  ASSETS[name]=run('upload-image','--file',str(OUT/'assets'/name)).splitlines()[-1]
  (SRC/'assets.json').write_text(json.dumps(ASSETS,indent=2))
 return ASSETS[name]
FOOTNOTES=[]
def text(s,x,y,w,size=26,c='F1F5F9',weight=500,font='IBM_Plex_Sans',extra=''):
 if y>=625 and size<=19:
  FOOTNOTES.append(s)
  return ''
 fw={400:'font-normal',500:'font-medium',600:'font-semibold',700:'font-bold',800:'font-extrabold'}[weight]
 return f'<div data-text="1" class="absolute left-[{x}px] top-[{y}px] w-[{w}px] text-[{size}px] leading-[1.12] text-[#{c}] font-[\'{font}\'] {fw} {extra}">'+html.escape(s).replace('\n','<br/>')+'</div>'
def rule(x,y,w,c='2DD4BF',h=1):return f'<div class="absolute left-[{x}px] top-[{y}px] w-[{w}px] h-[{h}px] bg-[#{c}]"></div>'
def rect(x,y,w,h,c):return rule(x,y,w,c,h)
def image(name,x,y,w,h,fit='contain',extra=''):
 return f'<img src="{asset(name)}" alt="{html.escape(name)}" class="absolute left-[{x}px] top-[{y}px] w-[{w}px] h-[{h}px] object-{fit} {extra}"/>'
def label(s,x=48,y=36,c='2DD4BF',w=1120):return text(s.upper(),x,y,w,13,c,600,extra='tracking-[2.4px]')
def title(s,x=48,y=78,w=1160,size=48,c='F1F5F9'):return text(s,x,y,w,size,c,500,'Oswald',extra='tracking-[-0.3px]')
def footer(n,s,dark=False):
 FOOTNOTES.append(s)
 return ''
S=[]; JS=[]
def slide(body,bg='070F1C',note=None):
 i=len(S); note=note if note is not None else NOTES[min(i,13)]['speech']
 if FOOTNOTES:note+='\n\nДжерела та методичні примітки:\n'+'\n'.join(FOOTNOTES); FOOTNOTES.clear()
 if i==1:note+='\n\nФото: ДСНС України (State Emergency Service of Ukraine), 7 червня 2023. CC BY 4.0, https://creativecommons.org/licenses/by/4.0 . Джерело: '+json.loads((SRC/'photo-provenance.json').read_text(encoding='utf-8'))[0]['source_page']
 if i==2:note+='\n\nСупутникові знімки: NASA Earth Observatory / Lauren Dauphin, Landsat 9 OLI-2, дані USGS. Дати: 17 травня та 18 червня 2023. https://science.nasa.gov/earth/earth-observatory/canals-in-ukraine-are-drying-up-151622/ . Побуріння полів може бути пов’язане зі збиранням врожаю і саме по собі не доводить посуху.'
 S.append(f'<section class="relative h-[720px] w-[1280px] overflow-hidden bg-[#{bg}] font-[\'IBM_Plex_Sans\']" data-speaker-note="{html.escape(note,quote=True)}">{body}</section>')
def chart(cid,x,y,w,h,labels,series,dark=False,kind='line',ylim=None,focus=None,axis='x',legend=True):
 color='#A6BAD1' if dark else '#526579'; grid='#25374B' if dark else '#DCE5EE'
 datasets=[]
 for s in series:
  datasets.append({'borderWidth':3.5,'pointRadius':0,'pointHoverRadius':0,'tension':0,'spanGaps':False,**s})
 opts={'responsive':False,'animation':False,'maintainAspectRatio':False,'devicePixelRatio':3,
       'indexAxis':axis,'layout':{'padding':{'top':24,'right':20,'bottom':0,'left':0}},
       'plugins':{'legend':{'display':legend,'position':'bottom','align':'start','labels':{'color':color,'usePointStyle':True,'pointStyle':'line','padding':22,'font':{'family':'IBM Plex Sans','size':15}}},'tooltip':{'enabled':False}},
       'scales':{'x':{'grid':{'display':False},'border':{'display':False},'ticks':{'color':color,'font':{'family':'IBM Plex Sans','size':14},'maxRotation':0,'autoSkip':True,'maxTicksLimit':12}},
                 'y':{'grid':{'color':grid},'border':{'display':False},'ticks':{'color':color,'font':{'family':'IBM Plex Sans','size':14},'padding':10}}}}
 if ylim:opts['scales']['y'].update(min=ylim[0],max=ylim[1])
 plugins=[]
 if focus is not None:
  # Chart.js plugin adds only an annotation band; values remain unchanged.
  plugins.append("{id:'focus',beforeDatasetsDraw(c){const {ctx,chartArea:a,scales:{x}}=c;const px=x.getPixelForValue("+str(focus)+");ctx.save();ctx.fillStyle='"+('#38BDF81C' if dark else '#38BDF81A')+"';ctx.fillRect(px-23,a.top,46,a.bottom-a.top);ctx.restore();}}")
 config={'type':kind,'data':{'labels':labels,'datasets':datasets},'options':opts}
 raw=json.dumps(config,ensure_ascii=False)
 if plugins:raw=raw[:-1]+',"plugins":['+','.join(plugins)+']}'
 JS.append(f'new Chart(document.querySelector("#{cid}"),{raw});')
 return f'<canvas id="{cid}" width="{w}" height="{h}" class="absolute left-[{x}px] top-[{y}px] w-[{w}px] h-[{h}px]"></canvas>'
def line(name,data,c,dash=None,**kw):
 d={'label':name,'data':data,'borderColor':'#'+c,'backgroundColor':'#'+c,**kw}
 if dash:d['borderDash']=dash
 return d
def selected(start,end,field='value',source=U):return [r[field] for r in source['rows'] if start<=r['date']<=end]
MONTHS=['Січ','Лют','Бер','Кві','Тра','Чер','Лип','Сер','Вер','Жов','Лис','Гру']
COLD=[r for r in U['rows'] if '2011-07'<=r['date']<='2012-06']
def coldplot(cid,x,y,w,h,dark=False):
 return chart(cid,x,y,w,h,[MONTHS[int(r['date'][5:])-1] for r in COLD],
  [line('Фактична температура',[r['value'] for r in COLD],'38BDF8' if dark else '087EA4'),line('Норма 1991–2020',[r['normal'] for r in COLD],'8FA5BF',[7,6])],dark,ylim=(-15,25),focus=7)

def concepts():
 # A / Cinematic Earth: dramatic image planes and planetary scale.
 slide(image('earth-europe.png',410,-6,880,720)+label('A / CINEMATIC EARTH')+title('ОБРІЙ',48,200,850,112)+text('Від події\nдо доказу',54,354,500,42,weight=500,font='Oswald')+rule(54,543,100,h=3)+text('Магістерська робота · Лінник Максим',54,582,750,20))
 slide(image('flood',0,0,1280,720,'cover')+'<div class="absolute inset-0 bg-gradient-to-t from-[#070F1C] via-[#070F1C]/10 to-transparent"></div>'+label('A / ПОДІЯ ТА НАСЛІДКИ')+title('Подія триває мить.\nНаслідки — роками.',48,421,1190,61)+text('Війна зробила тему безпеки особисто важливою для мене.',52,631,1080,23))
 slide(image('earth-europe.png',300,-55,1020,820)+label('A / PRODUCT REVEAL')+title('Побачити\nмасштаб.',48,123,500,62)+text('6 221',48,405,430,92,'2DD4BF',700,'Oswald')+text('унікальна подія · GDIS\n2000–2018',52,523,410,23))
 slide(label('A / ТЕМПЕРАТУРНА АНОМАЛІЯ')+title('Холод поза нормою.',48,83,900,52)+coldplot('a-cold',48,236,920,405,True)+text('−6,86°',930,157,305,64,'38BDF8',700,'Oswald')+text('Лютий 2012\nУкраїна · індекс сітки',942,253,290,22,'A6BAD1'))
 # B / Scientific Editorial: expansive white space, images as editorial evidence.
 slide(label('B / SCIENTIFIC EDITORIAL',c='087EA4')+title('ОБРІЙ',48,95,900,122,'070F1C')+text('Від події до доказу',54,244,1080,32,'334155',font='Oswald')+image('satellite',0,330,1280,390,'cover')+rect(970,330,310,390,'2DD4BF')+text('ДАНІ\nАНАЛІЗ\nВИСНОВОК',1000,410,240,30,'070F1C',700,'Oswald'),'F1F5F9')
 slide(image('flood',0,0,790,720,'cover')+rect(790,0,490,720,'F1F5F9')+label('B / ОСОБИСТА МОТИВАЦІЯ',818,42,'087EA4',420)+title('Подія\nтриває\nмить.',822,139,410,65,'070F1C')+rule(824,411,356,'070F1C')+text('Наслідки —\nроками.',824,446,410,45,'070F1C',700,'Oswald'),'F1F5F9')
 slide(label('B / ГЕОГРАФІЯ ПОДІЙ',c='087EA4')+title('Коли таблиця\nстає планетою.',48,100,610,62,'070F1C')+image('earth-europe.png',525,90,755,620)+text('6 221',48,429,470,89,'087EA4',700,'Oswald')+text('унікальна подія\nGDIS · 2000–2018',52,548,450,23,'526579'),'F1F5F9')
 slide(label('B / АНАЛІТИЧНА ІСТОРІЯ',c='087EA4')+title('Лютий, який вийшов за норму.',48,78,1180,49,'070F1C')+text('−6,86 °C',48,168,550,85,'087EA4',700,'Oswald')+text('Факт −10,46 °C\nНорма −3,60 °C',766,184,450,27,'526579')+coldplot('b-cold',48,288,1170,352),'F1F5F9')
 # C / GeoAnalytics Premium: product-centric geometry and high contrast data.
 slide(image('earth-asia.png',285,-140,1080,880)+rect(0,0,378,720,'101E30')+label('C / GEOANALYTICS PREMIUM')+title('ОБРІЙ',48,185,800,110)+text('Від події\nдо доказу',52,372,490,43,font='Oswald')+rule(52,548,244,'38BDF8',3)+text('Географія. Дані. Рішення.',52,586,600,22,'A6BAD1'))
 slide(image('flood',0,0,1280,720,'cover')+rect(0,0,420,720,'101E30')+label('C / ПОДІЯ',48,38)+title('Подія\nтриває\nмить.',48,133,430,62)+text('Наслідки —\nроками.',48,461,430,44,'FFB454',700,'Oswald'))
 slide(label('C / PRODUCT REVEAL')+image('product-hero.png',0,100,1280,497)+rect(0,585,1280,135,'101E30')+title('Один простір для дослідження.',48,611,1180,43))
 slide(rect(0,0,430,720,'101E30')+label('C / АНАЛІТИКА',48,37)+title('−6,86',44,167,400,88)+text('°C від норми',52,287,350,29,'38BDF8')+text('Лютий 2012\nУкраїна',52,476,350,27,'A6BAD1')+coldplot('c-cold',473,160,754,427)+text('Факт проти календарної норми',485,89,700,23,'070F1C',600),'F1F5F9')

def final_deck():
 # 01 / Planetary scale, a new cover rather than an academic title template.
 slide(image('earth-europe.png',354,-64,1015,852)+label('ГЕОАНАЛІТИЧНИЙ ВЕБЗАСТОСУНОК')+title('ОБРІЙ',44,204,960,151)+text('Від події\nдо доказу',52,392,570,44,weight=500,font='Oswald')+rule(52,557,100,h=3)+text('Магістерська робота\nЛінник Максим',52,597,650,21,'A6BAD1')+text('Статистика надзвичайних ситуацій',725,678,510,14,'8FA5BF',400))

 # 02 / The original flood photograph becomes the whole image plane.
 slide(image('flood',0,0,1280,720,'cover')+'<div class="absolute inset-0 bg-gradient-to-t from-[#070F1C] via-[#070F1C]/20 to-transparent"></div>'+label('01 / ОСОБИСТА МОТИВАЦІЯ',48,36,'F1F5F9')+title('Подія триває мить.\nНаслідки — роками.',48,403,1180,64)+text('Війна зробила тему безпеки\nособисто важливою для мене.',52,595,1080,25)+text('Побачити зміни. Порівняти періоди. Зрозуміти масштаб.',52,682,1120,15,'D4E1EF',400))

 # 03 / The satellite image is the research surface; questions sit on a datum.
 slide(image('satellite-before.jpg',0,160,638,302,'cover')+image('satellite-hd.jpg',642,160,638,302,'cover')+rect(0,0,1280,160,'070F1C')+text('17 травня 2023',48,174,550,20,weight=600)+text('18 червня 2023',690,174,550,20,weight=600)+label('02 / ВІД ПОДІЇ ДО ЗАПИТАННЯ',48,25)+title('Що змінилося —\nі як це перевірити?',48,55,1100,41)+rect(0,462,1280,258,'070F1C')+rule(48,462,1184,'38BDF8',2)+label('ТЕРИТОРІЯ',48,492,w=350)+title('Де?',48,526,350,56)+text('Місце та джерело спостережень',52,614,350,21,'A6BAD1')+label('ЧАС',472,492,w=350)+title('Коли?',472,526,350,56)+text('Період і база порівняння',476,614,350,21,'A6BAD1')+label('МАСШТАБ',884,492,w=350)+title('Наскільки?',884,526,350,50)+text('Показник, метод, обмеження',888,614,350,21,'A6BAD1'))

 # 04 / Real canvas at three times device resolution, no frame or controls.
 slide(image('earth-europe.png',221,-99,1114,906)+label('03 / ВІД ПРОБЛЕМИ ДО РІШЕННЯ')+title('Побачити\nмасштаб.',48,125,500,64)+text('6 221',48,432,450,94,'2DD4BF',700,'Oswald')+text('унікальна подія',52,544,440,25)+text('29 864 геолокації · 2000–2018',52,601,930,24,'A6BAD1')+footer(4,'GDIS / EM-DAT · Маркери — адміністративні геолокації подій, а не точні епіцентри.',True))

 # 05 / A genuine full-width product panel rather than a collage of thumbnails.
 slide(label('04 / МОЖЛИВОСТІ СИСТЕМИ')+title('Досліджувати. Пояснювати.',48,79,1180,55)+image('product-hero.png',0,159,1280,497)+rect(0,605,1280,115,'101E30')+text('Географія подій',48,635,360,25,weight=600)+text('Погодні ряди',480,635,360,25,weight=600)+text('Аналіз і прогноз',909,635,340,25,weight=600)+footer(5,'Глобус · фільтри · вибір подій · аналітичні графіки · експорт із метаданими',True))

 # 06 / Vertical user journey next to a large, authentic chart fragment.
 slide(label('05 / ШЛЯХ КОРИСТУВАЧА',c='087EA4')+title('Від питання\nдо висновку.',48,92,470,51,'070F1C')+rule(48,259,335,'BCCCD9')+text('01',48,302,60,22,'087EA4',700)+text('Обрати дані\nй територію',125,299,325,26,'070F1C',600)+text('02',48,411,60,22,'087EA4',700)+text('Задати період\nі норму',125,408,325,26,'070F1C',600)+text('03',48,520,60,22,'087EA4',700)+text('Порівняти\nта пояснити',125,517,325,26,'070F1C',600)+label('РЕАЛЬНИЙ ЕКРАН АНАЛІТИКИ',512,77,'087EA4',720)+image('workflow.png',480,123,770,466)+text('Україна · липень 2011 — червень 2012',512,610,720,22,'070F1C',600)+footer(6,'Температура — місячне середнє. Перед інтерпретацією перевіряється повнота ряду.'),'F1F5F9')

 # 07 / Cold: a datum split and the actual-to-normal gap, not seasonal decoration.
 slide(rect(0,0,431,720,'101E30')+label('06 / АНОМАЛІЯ ХОЛОДУ',48,36)+text('−6,86',43,161,398,93,'38BDF8',700,'Oswald')+text('°C від норми',52,276,340,31)+text('Лютий 2012\nУкраїна',52,382,330,30,weight=600,font='Oswald')+rule(52,485,320,'334B65')+text('Факт',52,517,120,18,'A6BAD1')+text('−10,46 °C',174,511,236,29)+text('Норма',52,577,120,18,'A6BAD1')+text('−3,60 °C',174,571,236,29)+label('ЗИМА ПОЗА ЗВИЧНИМ ХОДОМ',480,55,'087EA4',740)+title('Холодніший\nза звичний лютий.',478,96,750,43,'070F1C')+coldplot('cold-final',474,239,760,359)+text('1991–2020 · 30 лютневих значень у базі',490,626,730,19,'526579')+text('NASA POWER / MERRA-2 · індекс сітки України',490,681,730,13,'526579',400),'F1F5F9')

 # 08 / Heat: anomalies become a divergent column story, a different composition.
 hot=[r for r in U['rows'] if '2024-07'<=r['date']<='2025-06']
 slide(label('07 / АНОМАЛІЯ ТЕПЛА',c='FFB454')+text('+5,48°',44,104,670,125,'FFB454',700,'Oswald')+title('Січень 2025.\nТепло поза сезоном.',777,98,460,39)+text('Факт +0,40 °C\nНорма −5,08 °C',782,219,450,25,'A6BAD1')+chart('hot-final',48,319,1180,324,[MONTHS[int(r['date'][5:])-1] for r in hot],[{'label':'Аномалія температури, °C','data':[r['anomaly'] for r in hot],'backgroundColor':['#F87171' if r['date']=='2025-01' else '#FFB454' if r['anomaly']>=0 else '#38BDF8' for r in hot],'borderWidth':0,'barPercentage':0.56}],True,'bar',ylim=(-2,7),focus=6,legend=False)+footer(8,'Липень 2024 — червень 2025 · Україна, індекс сітки · база 1991–2020. Місячні, не добові значення.',True))

 # 09 / Rain: ratio-led composition and monthly sums against their own normals.
 rain=[r for r in R['rows'] if '2023-01'<=r['date']<='2023-12']
 slide(label('08 / НЕЗВИЧНІ ОПАДИ',c='087EA4')+title('Листопад, що перевищив норму.',48,80,1190,48,'070F1C')+chart('rain-final',48,202,755,368,MONTHS,[{'label':'Фактична сума, мм','data':[r['value'] for r in rain],'backgroundColor':['#087EA4' if r['date']=='2023-11' else '#8BD3E7' for r in rain],'borderWidth':0,'barPercentage':0.72},{'label':'Норма 1991–2020, мм','data':[r['normal'] for r in rain],'backgroundColor':'#C7D3E0','borderWidth':0,'barPercentage':0.72}],False,'bar',ylim=(0,120),focus=10)+text('2,38×',870,182,370,94,'087EA4',700,'Oswald')+text('від історичної норми',878,298,350,24,'526579')+rule(878,355,348,'BCCCD9')+text('104,23 мм',875,388,355,36,'070F1C',700,'Oswald')+text('факт · листопад 2023',878,439,350,20,'526579')+text('43,83 мм',875,492,355,33,'526579',600,'Oswald')+text('норма · 1991–2020',878,541,350,20,'526579')+rect(0,625,1280,95,'101E30')+text('+137,8% до норми',48,648,475,31,'38BDF8',600,'Oswald')+text('Місячна сума не доводить факт повені.',641,655,590,22)+text('NASA POWER / MERRA-2 · індекс сітки України',48,694,1100,12,'A6BAD1',400),'F1F5F9')

 # 10 / Trend: annual data rather than monthly seasonality, open editorial layout.
 years=U['annual']; fit=U['annual_trend']
 slide(label('09 / ІСТОРИЧНА ТЕНДЕНЦІЯ',c='087EA4')+title('Потепління —\nна масштабі десятиліть.',48,86,800,47,'070F1C')+text('+0,762',894,78,350,70,'087EA4',700,'Oswald')+text('°C за десятиліття',911,173,330,24,'526579')+chart('trend-final',48,258,1180,342,[r['year'] for r in years],[line('Річний індекс, °C',[r['temperature'] for r in years],'087EA4'),line('Лінійний тренд',[fit['intercept']+fit['slope']*r['year'] for r in years],'070F1C',[7,5])],ylim=(6,12))+text('26 повних років',52,622,600,27,'070F1C',600,'Oswald')+text('R² = 0,529',978,622,270,27,'526579',600,'Oswald')+footer(10,'2000–2025 · NASA POWER / MERRA-2 · річні температури зважено за календарними днями.'),'F1F5F9')

 # 11 / Forecast: show the actual series, held-out predictions, future and interval.
 hist=[r for r in F['history'] if r['date']>='2023-01']; dates=[r['date'] for r in hist]+[r['date'] for r in F['future']]
 actual={r['date']:r['actual'] for r in hist}; val={r['date']:r['predicted'] for r in F['validation']}; fut={r['date']:r for r in F['future']}
 ds=[line('Нижня межа',[fut[d]['low'] if d in fut else None for d in dates],'FFB454',borderWidth=0,backgroundColor='#FFB45426'),line('Діапазон',[fut[d]['high'] if d in fut else None for d in dates],'FFB454',borderWidth=0,backgroundColor='#FFB45426',fill='-1'),line('Фактичні дані',[actual.get(d) for d in dates],'2DD4BF'),line('Контрольний прогноз',[val.get(d) for d in dates],'38BDF8',[5,4]),line('Майбутня оцінка',[fut[d]['predicted'] if d in fut else None for d in dates],'FFB454')]
 plot=chart('forecast-final',48,239,1180,385,[MONTHS[int(d[5:])-1]+' '+d[2:4] for d in dates],ds,True,ylim=(-12,32),legend=False)
 # Vertical separators are Chart.js annotations in data coordinates.
 JS[-1]=JS[-1].replace('"options":', '"plugins":[{id:"periods",beforeDatasetsDraw(c){const {ctx,chartArea:a,scales:{x}}=c;ctx.save();ctx.setLineDash([5,5]);ctx.strokeStyle="#8FA5BF";[11.5,35.5].forEach(v=>{let p=x.getPixelForValue(v);ctx.beginPath();ctx.moveTo(p,a.top);ctx.lineTo(p,a.bottom);ctx.stroke();});ctx.restore();}}],"options":')
 slide(label('10 / ПРОГНОЗУВАННЯ')+title('Майбутня оцінка —\nіз видимими межами.',48,78,870,46)+text('2026',1002,80,240,59,'FFB454',700,'Oswald')+text('12 місяців',1007,164,230,23,'A6BAD1')+text('Факт',55,217,150,18,'2DD4BF',600)+text('Контроль',349,217,240,18,'38BDF8',600)+text('Майбутнє + діапазон',963,217,285,18,'FFB454',600)+plot+text('ARIMA(1,1,0) з дрейфом · Контроль: 2024–2025 · Майбутній прогноз: 2026',52,638,1170,21)+footer(11,'Показано 2023–2026; навчання контролю — 2000–2023. Діапазон емпіричний, без гарантії покриття.',True))

 # 12 / Accuracy: actual errors in a direct quantitative comparison, not a UI crop.
 mae=F['accuracy']['mae']; naive=F['baseline_accuracy']['mae']; imp=100*(1-mae/naive)
 bars=chart('mae-final',591,226,638,286,['ARIMA','Сезонний наївний'],[{'label':'MAE, °C','data':[mae,naive],'backgroundColor':['#087EA4','#9DAFC1'],'borderWidth':0,'barPercentage':0.42}],kind='bar',axis='y',legend=False)
 JS[-1]=JS[-1].replace('"options":','"plugins":[{id:"numbers",afterDatasetsDraw(c){const ctx=c.ctx;ctx.save();ctx.font="600 20px IBM Plex Sans";ctx.textAlign="right";ctx.textBaseline="middle";c.getDatasetMeta(0).data.forEach((bar,i)=>{ctx.fillStyle=i===0?"#FFFFFF":"#070F1C";ctx.fillText(c.data.datasets[0].data[i].toLocaleString("uk-UA",{minimumFractionDigits:3,maximumFractionDigits:3})+" °C",bar.x-16,bar.y);});ctx.restore();}}],"options":')
 slide(label('11 / ПЕРЕВІРКА ТОЧНОСТІ',c='087EA4')+title('Кращий за сезонний орієнтир.\nНа цьому контролі.',48,80,1190,45,'070F1C')+text('−8,72%',44,263,585,106,'087EA4',700,'Oswald')+text('менша середня\nабсолютна помилка',52,409,480,30,'526579')+label('СЕРЕДНЯ АБСОЛЮТНА ПОМИЛКА',737,214,'087EA4',480)+bars+rect(48,595,771,48,'101E30')+rect(822,595,406,48,'087EA4')+text('НАВЧАННЯ  2000–2023',68,610,720,17,weight=600)+text('КОНТРОЛЬ  2024–2025',843,610,360,17,weight=600)+footer(12,'24 контрольні місяці · одна перевірка не гарантує переваги надалі. Менша MAE — кращий результат.'),'F1F5F9')

 # 13 / Product maturity: asymmetrical page with a restrained roadmap.
 slide(rect(684,0,596,720,'F1F5F9')+label('12 / ПРАКТИЧНА ЦІННІСТЬ',48,36)+title('Прототип,\nщо вже дає\nвідповіді.',48,103,600,57)+image('earth-asia.png',-33,308,684,474)+label('СЬОГОДНІ',735,61,'087EA4',480)+text('Імпорт і перевірка даних\nГеографічне дослідження\nНорма, аномалії та тренди\nПрогноз і контроль\nЕкспорт із метаданими',735,111,485,27,'070F1C',500)+rule(735,325,485,'BCCCD9')+title('Наступний крок —\nповноцінний сервіс.',735,367,485,36,'070F1C')+text('Оновлення знімків\nКілька контрольних вікон\nПеревірка інтервалів',735,485,485,26,'526579')+text('Історична небезпека не є персональним ризиком\nі не передбачає майбутні катастрофи.',735,642,485,17,'526579'))

 # 14 / Close with the same narrative, a completely different visual experience.
 slide(image('earth-asia.png',446,18,910,792)+label('ВІД ПОДІЇ ДО ДОКАЗУ')+title('ОБРІЙ',43,104,1040,133)+text('Дані\nАналіз\nОбґрунтований висновок',52,329,690,39,weight=600,font='Oswald')+rule(52,538,120,h=3)+text('Дякую за увагу',52,603,800,28)+text('Лінник Максим · магістерська робота',52,678,1100,15,'A6BAD1',400))

def export(file):
 results={}
 for fmt in ['pptx','pdf','png']:
  result=json.loads(run('export','--html',str(file),'--format',fmt,'--title','Obriy Updated Edition','--json'))
  results[fmt]=result; (SRC/'exports_updated.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
  # Explicit user requirement: save PPTX, PDF and PNG in presentation_redesign_v2.
  data=urllib.request.urlopen(result['url'],timeout=180).read()
  if fmt=='png':
   (OUT/'slides_updated').mkdir(exist_ok=True)
   with zipfile.ZipFile(io.BytesIO(data)) as z:
    names=sorted([n for n in z.namelist() if n.lower().endswith('.png')],key=lambda n:[int(s) if s.isdigit() else s for s in re.split('(\\d+)',n)])
    for i,n in enumerate(names):
     # The user requests sharp full-screen images: retain 4K renders of the
     # identical HTML locally instead of the service's 1280x720 PNG variant.
     (OUT/'slides_updated'/f'{i+1:02}.png').write_bytes((OUT/'final-render-updated'/f'{i+1:02}.png').read_bytes())
  else:(OUT/f'Obriy_Master_Thesis_v2_updated.{fmt}').write_bytes(data)
 results['preview']=run('create-preview','--id',str(results['pptx']['id']))
 results['fonts']=run('list-fonts','--html',str(file))
 (SRC/'exports_updated.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(results,ensure_ascii=False),flush=True)

def document():
 return '<!doctype html><html lang="uk"><head><meta charset="utf-8"/>'+''.join('<link href="'+font.replace('&','&amp;')+'" rel="stylesheet"/>' for font in FONTS)+'<script src="https://cdn.tailwindcss.com"></script><script src="https://cdn.jsdelivr.net/npm/chart.js"></script></head><body class="m-0 p-0"><main id="presentation-slides-wrapper" class="m-0 w-[1280px] p-0">'+''.join(S)+'</main><script>document.fonts.ready.then(()=>{'+''.join(JS)+'});</script></body></html>'

if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'concepts'
 if mode=='concepts':concepts()
 else:final_deck()
 temp=Path(run('create-temp'))
 try:
  file=temp/'presentation.html'; file.write_text(document(),encoding='utf-8')
  subprocess.run([sys.executable,'-X','utf8',str(HELPER.parent/'validate_html.py'),str(file)],check=True)
  subprocess.run(['node',str(SRC/'render.mjs'),str(file),mode],cwd=ROOT,check=True)
  if mode=='export':export(file)
 finally:run('cleanup-temp','--path',str(temp))
