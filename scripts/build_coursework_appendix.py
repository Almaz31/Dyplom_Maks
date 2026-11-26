"""Build a separate illustrated appendix from the repository's UI screenshots."""
from pathlib import Path

from PIL import Image
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
PARTS = DOCS / 'assets/appendix-screens'
PARTS.mkdir(parents=True, exist_ok=True)
screens = [
    ('final-home', 'Головна сторінка', 'Загальний огляд застосунку «Обрій» та навігація між його розділами.'),
    ('final-disasters', 'Катастрофи України', 'Огляд карти та каталогу подій. Подія і її територіальна прив’язка є різними одиницями підрахунку.'),
    ('second-datasets', 'Каталог наборів даних', 'Вибір джерела й доступ до імпорту. Походження та часові межі набору визначають контекст подальшого аналізу.'),
    ('world-temperature', 'Світова карта температури', 'Просторове відображення погодного показника. Картографічна інтерполяція не створює нових спостережень.'),
    ('second-analytics', 'Аналітичний центр', 'Приклад для України, NASA POWER, 2000–2025: фільтри, історія температури, аномалії, теплова карта та таблиця результатів.'),
    ('second-analytics-mobile', 'Аналітика на мобільному екрані', 'Адаптивне подання фільтрів, графіків та результатів на вузькому екрані.'),
]
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.top_margin, sec.bottom_margin = Cm(2), Cm(2)
sec.left_margin, sec.right_margin = Cm(3), Cm(1)
normal = doc.styles['Normal']
normal.font.name, normal.font.size = 'Times New Roman', Pt(14)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(6)
for name in ['Title', 'Heading 1']:
    doc.styles[name].font.name = 'Times New Roman'
    doc.styles[name].font.size = Pt(14)
    doc.styles[name].font.bold = True
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
footer._p.append(field)
doc.add_heading('ДОДАТОК А', 0).alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_heading('Загальні скриншоти вебзастосунку «Обрій»', 1)
doc.add_paragraph('Додаток до курсової роботи «Статистика надзвичайних ситуацій».')
doc.add_paragraph('Знімки взято зі збережених матеріалів docs/ui-review. Вони ілюструють загальну будову інтерфейсу; дати, лічильники та доступні джерела відповідають стану на момент створення знімків. Дата укладання додатка — 26.11.2026. Числові результати повторного аналізу наведено в підрозділі 2.13 пояснювальної записки.')
doc.add_paragraph('Довгі екрани розділено на послідовні фрагменти без зміни масштабу їхніх даних. Кожна сторінка має підпис рисунка; позначення частин дозволяють відновити порядок перегляду.')
manifest = ['# Додаток А. Загальні скриншоти вебзастосунку «Обрій»', '',
            'Окремий Word-файл: [Додаток А — Скріншоти застосунку.docx](Додаток%20А%20—%20Скріншоти%20застосунку.docx).', '',
            'Знімки з docs/ui-review; дата укладання 26.11.2026. Це збережені огляди інтерфейсу, а не нові знімки запуску.', '']
for number, (name, title, description) in enumerate(screens, 1):
    source = DOCS / 'ui-review' / f'{name}.png'
    with Image.open(source) as im:
        # A 16 cm wide image has at most 19 cm height, leaving room for captions.
        chunk_height = max(1, int(im.width * 19 / 16))
        count = (im.height + chunk_height - 1) // chunk_height
        for part in range(count):
            doc.add_page_break()
            p = doc.add_paragraph(title)
            p.runs[0].bold = True
            p.paragraph_format.keep_with_next = True
            crop = im.crop((0, part * chunk_height, im.width, min((part + 1) * chunk_height, im.height)))
            target = PARTS / f'{name}-{part + 1}.png'
            crop.save(target)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(str(target), width=Cm(16))
            suffix = f' (частина {part + 1} з {count})' if count > 1 else ''
            caption = doc.add_paragraph(f'Рисунок А.{number} — {title}{suffix}')
            caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
            caption.paragraph_format.line_spacing = 1
            caption.runs[0].font.size = Pt(12)
            p = doc.add_paragraph(description)
            p.paragraph_format.line_spacing = 1
            p.runs[0].font.size = Pt(12)
    manifest += [f'## Рисунок А.{number} — {title}', '', description, '', f'![{title}](ui-review/{name}.png)', '']
doc.save(DOCS / 'Додаток А — Скріншоти застосунку.docx')
(DOCS / 'Додаток А — Скріншоти застосунку.md').write_text('\n'.join(manifest), encoding='utf-8')
print(f'Appendix created: {len(doc.inline_shapes)} image fragments, {len(screens)} figures')
