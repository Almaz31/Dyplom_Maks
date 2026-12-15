"""Remove upper captions from the existing 13-slide deck, preserving other content."""
from pathlib import Path

import fitz
from PIL import Image, ImageOps, ImageDraw
from pptx import Presentation

OUT = Path(__file__).resolve().parents[1]
NAME = 'Obriy_Master_Thesis_7min'
TARGET = NAME + '_no_labels'


def main():
    deck = Presentation(OUT / f'{NAME}.pptx')
    removed = []
    for slide in deck.slides:
        matches = [shape for shape in slide.shapes
                   if shape.has_text_frame and shape.text.strip()
                   and abs(shape.left / 914400 - .5) < .03
                   and shape.top / 914400 < .45]
        assert len(matches) == 1, [shape.text for shape in matches]
        removed.append(matches[0].text)
        element = matches[0]._element
        element.getparent().remove(element)
    deck.save(OUT / f'{TARGET}.pptx')

    pdf = fitz.open(OUT / f'{NAME}.pdf')
    assert len(pdf) == len(removed) == 13
    for page in pdf:
        lines = [line for block in page.get_text('dict')['blocks']
                 for line in block.get('lines', [])
                 if abs(line['bbox'][0] - 36) < 1 and line['bbox'][1] < 30]
        assert len(lines) == 1, lines
        page.add_redact_annot(fitz.Rect(lines[0]['bbox']), fill=None)
        page.apply_redactions(images=0, graphics=0)
    pdf.save(OUT / f'{TARGET}.pdf', garbage=4, deflate=True)

    images = OUT / 'slides_7min_no_labels'
    images.mkdir(exist_ok=True)
    thumbs = []
    for i, page in enumerate(pdf):
        pix = page.get_pixmap(matrix=fitz.Matrix(4, 4), alpha=False)
        pix.save(images / f'{i+1:02}.png')
        im = Image.frombytes('RGB', [pix.width, pix.height], pix.samples)
        thumbs.append(ImageOps.contain(im, (384, 216)))
    preview = Image.new('RGB', (4 * 400, 4 * 246), '#dce5ee')
    draw = ImageDraw.Draw(preview)
    for i, im in enumerate(thumbs):
        x, y = (i % 4) * 400 + 8, (i // 4) * 246 + 8
        preview.paste(im, (x, y))
        draw.text((x, y + 220), str(i + 1), fill='#070f1c')
    preview.save(OUT / 'preview_7min_no_labels.png')

    check = Presentation(OUT / f'{TARGET}.pptx')
    for slide, caption in zip(check.slides, removed):
        assert all(not s.has_text_frame or s.text != caption for s in slide.shapes)
    print(f'Removed {len(removed)} captions; verified PPTX and PDF; rendered 13 PNGs.')


if __name__ == '__main__':
    main()
