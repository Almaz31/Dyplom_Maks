"""Render explicit LaTeX spans as editable Office Math (OMML), not text runs."""
from functools import lru_cache
import os
from pathlib import Path
import re

from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from latex2mathml.converter import convert
from lxml import etree


@lru_cache(maxsize=1)
def math_transform():
    configured = os.environ.get('MML2OMML_XSL')
    candidates = [Path(configured)] if configured else []
    for root in ('C:/Program Files (x86)/Microsoft Office', 'C:/Program Files/Microsoft Office'):
        candidates.extend(Path(root).glob('**/MML2OMML.XSL'))
    path = next((p for p in candidates if p.is_file()), None)
    if path is None:
        raise RuntimeError('Set MML2OMML_XSL to the Microsoft Office MML2OMML.XSL stylesheet path')
    return etree.XSLT(etree.parse(str(path)))


def equation(latex, display=False):
    mathml = etree.fromstring(convert(latex, display='block' if display else 'inline').encode('utf-8'))
    result = math_transform()(mathml).getroot()
    if result.tag != qn('m:oMath'):
        raise ValueError(f'Expected an Office Math expression: {latex}')
    for operator in result.iter(qn('m:nary')):
        operand = operator.find(qn('m:e'))
        if operand is None or len(operand) == 0:
            raise ValueError(f'Empty operator operand; group the expression with braces: {latex}')
    for run in result.iter(qn('m:r')):
        text = ''.join(run.itertext())
        if re.fullmatch(r'(min|max|arg|corr|rank|MAE|RMSE|ARIMA|IQR|year|years|days|valid|expected|first|last|end|country|space|ref)', text):
            math_properties = run.find(qn('m:rPr'))
            if math_properties is None:
                math_properties = OxmlElement('m:rPr'); run.insert(0, math_properties)
            style = math_properties.find(qn('m:sty'))
            if style is None:
                style = OxmlElement('m:sty'); math_properties.append(style)
            style.set(qn('m:val'), 'p')
        properties = OxmlElement('w:rPr')
        fonts = OxmlElement('w:rFonts')
        for attr in ('ascii', 'hAnsi', 'cs'):
            fonts.set(qn('w:'+attr), 'Cambria Math')
        properties.append(fonts)
        size = OxmlElement('w:sz'); size.set(qn('w:val'), '28')
        properties.append(size)
        no_proof = OxmlElement('w:noProof'); properties.append(no_proof)
        run.insert(1 if run.find(qn('m:rPr')) is not None else 0, properties)
    return result


def add_inline(paragraph, text):
    """Only marked $...$ is math; preserve punctuation, prose and file paths."""
    if len(re.findall(r'(?<!\\)\$', text)) % 2:
        raise ValueError(f'Unbalanced inline math delimiters: {text}')
    for index, part in enumerate(re.split(r'(?<!\\)\$([^$]+)\$', text)):
        if index % 2:
            paragraph._p.append(equation(part))
        elif part:
            paragraph.add_run(part)


def add_display(document, latex, number=None):
    # Split long groups deliberately; every formula keeps its original number.
    lines = re.split(r'\\\\\s*', latex)
    table = document.add_table(rows=len(lines), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width, table.columns[1].width = Cm(15), Cm(2)
    borders = OxmlElement('w:tblBorders')
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        element = OxmlElement('w:'+edge); element.set(qn('w:val'), 'nil'); borders.append(element)
    table._tbl.tblPr.append(borders)
    for index, line in enumerate(lines):
        table.cell(index, 0).width = Cm(15)
        table.cell(index, 1).width = Cm(2)
        p = table.cell(index, 0).paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = index < len(lines)-1
        math_paragraph = OxmlElement('m:oMathPara')
        properties = OxmlElement('m:oMathParaPr')
        alignment = OxmlElement('m:jc'); alignment.set(qn('m:val'), 'center')
        properties.append(alignment); math_paragraph.append(properties)
        math_paragraph.append(equation(line.strip(), display=True))
        p._p.append(math_paragraph)
        row_properties = table.rows[index]._tr.get_or_add_trPr()
        row_properties.append(OxmlElement('w:cantSplit'))
    number_cell = table.cell(0, 1)
    if len(lines) > 1:
        number_cell = number_cell.merge(table.cell(len(lines)-1, 1))
    number_cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    cell_properties = number_cell._tc.get_or_add_tcPr()
    cell_properties.append(OxmlElement('w:noWrap'))
    margins = OxmlElement('w:tcMar')
    for edge in ('left', 'right'):
        margin = OxmlElement('w:'+edge)
        margin.set(qn('w:w'), '0'); margin.set(qn('w:type'), 'dxa')
        margins.append(margin)
    cell_properties.append(margins)
    p = number_cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.right_indent = Cm(.2)
    if number:
        p.add_run(number)
