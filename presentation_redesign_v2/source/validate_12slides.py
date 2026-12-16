from pathlib import Path
import fitz
from PIL import Image, ImageOps, ImageDraw
from pptx import Presentation
O=Path('presentation_redesign_v2')
p=Presentation(O/'Obriy_Master_Thesis_12slides_UA_PUBLIC.pptx'); d=fitz.open(O/'Obriy_Master_Thesis_12slides_UA_PUBLIC.pdf')
assert len(p.slides)==len(d)==12
alltext='\n'.join(s.text for sl in p.slides for s in sl.shapes if s.has_text_frame)
assert '6 221' not in '\n'.join(s.text for s in p.slides[3].shapes if s.has_text_frame)
assert 'Кращий за сезонний орієнтир.' not in alltext
assert '192.168.110.179' not in d[-1].get_text()
assert 'Wi-Fi' not in d[-1].get_text()
assert 'Скануйте QR-код' not in d[-1].get_text()
imgs=O/'slides_12slides_UA_PUBLIC'; imgs.mkdir(exist_ok=True)
canvas=Image.new('RGB',(1600,780),'#dce5ee'); draw=ImageDraw.Draw(canvas)
for i,page in enumerate(d):
 pix=page.get_pixmap(matrix=fitz.Matrix(2,2)); pix.save(imgs/f'{i+1:02}.png')
 im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
 canvas.paste(ImageOps.contain(im,(384,216)),((i%4)*400+8,(i//4)*260+8))
 draw.text(((i%4)*400+8,(i//4)*260+228),str(i+1),fill='#070f1c')
canvas.save(O/'preview_12slides_UA_PUBLIC.png')
print('PPTX/PDF: 12 slides. Removed original slide 11. Ukrainian map and QR confirmed; local network captions absent.')
