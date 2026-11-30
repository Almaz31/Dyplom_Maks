"""Build the note, including native Word equations; see requirements-docs.txt."""
import argparse
import os
from pathlib import Path
import re
import subprocess

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from word_math import add_inline, add_display

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output', type=Path, help='Optional output path, e.g. when the original is open in Word')
args = parser.parse_args()

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / 'docs/Пояснювальна записка.md'
requirements = ROOT / 'Docs_for_info/Вимоги'
document = Document(requirements / 'Титульна сторінка 2.docx')
for paragraph in document.paragraphs:
    if '____________________________________' in paragraph.text:
        paragraph.text = '«Статистика надзвичайних ситуацій»'
    elif paragraph.text.strip() == '____________________':
        paragraph.text = 'Лінник Максим'
    elif 'Керівник:' in paragraph.text:
        paragraph.text = 'Керівник: доц. Базилевич І. Б.'
section = document.sections[0]
section.page_width, section.page_height = Cm(21), Cm(29.7)
section.top_margin, section.bottom_margin = Cm(2), Cm(2)
section.left_margin, section.right_margin = Cm(3), Cm(1)
normal = document.styles['Normal']
normal.font.name = 'Times New Roman'
normal.font.size = Pt(14)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.first_line_indent = Cm(1.25)
normal.paragraph_format.space_after = Pt(0)
for name in ('Title', 'Heading 1', 'Heading 2'):
    style = document.styles[name] if name in document.styles else document.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    style.font.name = 'Times New Roman'
    style.font.size = Pt(14)
    style.font.bold = True
    style.paragraph_format.first_line_indent = Cm(0)
    style.paragraph_format.space_before = Pt(14)
    style.paragraph_format.space_after = Pt(10)
    if name.startswith('Heading'):
        outline = OxmlElement('w:outlineLvl')
        outline.set(qn('w:val'), str(int(name[-1])-1))
        style.element.get_or_add_pPr().append(outline)
if 'List Bullet' not in document.styles:
    document.styles.add_style('List Bullet', WD_STYLE_TYPE.PARAGRAPH).base_style = normal
for p in document.paragraphs:
    if p.text.strip():
        p.text = p.text.strip()
    if any(label in p.text for label in ('Виконав:', 'спеціальності', 'Лінник Максим', 'Керівник:', 'Рецензент:')):
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.first_line_indent = Cm(0)
    for run in p.runs:
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)

section.different_first_page_header_footer = True
header = section.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
header._p.append(field)
# The task form is printed and inserted separately by the author.
in_contents = False
text = source.read_text(encoding='utf-8')
# The title comes from the university template. Keep the abstract after the contents.
abstract = text.split('## АНОТАЦІЯ\n', 1)[1].split('## ЗМІСТ', 1)[0]
text = '## ЗМІСТ' + text.split('## ЗМІСТ', 1)[1]
text = text.replace('## ВСТУП', '## АНОТАЦІЯ\n' + abstract + '\n## ВСТУП', 1)
for line in text.splitlines():
    if not line.strip():
        continue
    if line.startswith('## ЗМІСТ'):
        document.add_page_break()
        contents_heading = document.add_paragraph('ЗМІСТ')
        contents_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        contents_heading.paragraph_format.first_line_indent = Cm(0)
        contents_heading.runs[0].bold = True
        p = document.add_paragraph()
        toc = OxmlElement('w:fldSimple')
        toc.set(qn('w:instr'), 'TOC \\o "1-2" \\h \\z \\u')
        p._p.append(toc)
        in_contents = True
        continue
    if in_contents and line != '## АНОТАЦІЯ':
        continue
    if line == '## АНОТАЦІЯ':
        in_contents = False
    display = re.fullmatch(r'\$\$(.*?)\$\$(?:\s*(\([\d.]+\)))?', line)
    if display:
        add_display(document, display.group(1), display.group(2))
    elif re.fullmatch(r'!\[(.*?)\]\((.*?)\)', line):
        match = re.fullmatch(r'!\[(.*?)\]\((.*?)\)', line)
        p = document.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.add_run().add_picture(str(source.parent / match.group(2)), width=Cm(1.4))
        caption = document.add_paragraph(match.group(1))
        caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
        caption.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.keep_with_next = True
    elif line.startswith('# '):
        p = document.add_heading(line[2:], level=0)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif line.startswith('## '):
        title = line[3:]
        if title.startswith(('АНОТАЦІЯ', 'ВСТУП', '1.', '2.', 'ВИСНОВКИ', 'СПИСОК')):
            document.add_page_break()
        p = document.add_heading(title, level=1)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif line.startswith('### '):
        document.add_heading(line[4:], level=2)
    elif line.startswith('- '):
        add_inline(document.add_paragraph(style='List Bullet'), line[2:])
    else:
        p = document.add_paragraph()
        add_inline(p, line)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if re.match(r'^\d+\. ', line):
            p.paragraph_format.first_line_indent = Cm(0)

target = args.output or source.with_suffix('.docx')
math_properties = OxmlElement('m:mathPr')
math_font = OxmlElement('m:mathFont'); math_font.set(qn('m:val'), 'Cambria Math')
math_properties.append(math_font)
document.settings.element.append(math_properties)
update = OxmlElement('w:updateFields')
update.set(qn('w:val'), 'true')
document.settings.element.append(update)
document.save(target)
if os.name == 'nt':
    subprocess.run([
        'powershell.exe', '-NoProfile', '-ExecutionPolicy', 'Bypass',
        '-File', str(ROOT / 'scripts/update_word_fields.ps1'),
        '-DocumentPath', str(target.resolve()),
        '-AppendixPath', str(ROOT / 'docs/Додаток А — Скріншоти застосунку.docx'),
    ], check=True)
print(f'Document created successfully; {len(document.paragraphs)} paragraphs')
