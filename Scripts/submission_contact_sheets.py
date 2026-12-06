"""Derivative review thumbnails only; originals never edited. Requires Pillow."""
import json,math,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from Backend.catalog import Catalog
from PIL import Image,ImageDraw,ImageFont,ImageOps
OUT=ROOT/'Reports/contact_sheets';OUT.mkdir(parents=True,exist_ok=True)
def font(size):
    for p in [Path('C:/Windows/Fonts/segoeui.ttf'),Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')]:
        if p.exists():return ImageFont.truetype(str(p),size)
    return ImageFont.load_default()
rows=list(Catalog().tasks.values());index=[]
for page in range(math.ceil(len(rows)/36)):
    subset=rows[page*36:(page+1)*36];im=Image.new('RGB',(1600,100+9*270),(23,43,42));d=ImageDraw.Draw(im)
    d.text((24,16),f'ARAssemblyGuard | Validated library | {page+1}/4',font=font(29),fill='#eadfcb')
    d.text((24,58),'One original first-view thumbnail per task; inspect all full-resolution views in Studio. No new render or validation implied.',font=font(16),fill='#a8b5aa')
    for j,t in enumerate(subset):
        x=(j%4)*400;y=100+(j//4)*270
        with Image.open(t['paths'][0]) as source:thumb=ImageOps.contain(source.convert('RGB'),(384,216))
        im.paste(thumb,(x+8,y));d.text((x+8,y+218),f'{page*36+j+1:03} | {t["stage"]} | {len(t["paths"])} view(s)',font=font(17),fill='#d4bc8e')
        d.text((x+8,y+242),t['id'],font=font(14),fill='#e6dfd2');index.append({'number':page*36+j+1,'task_id':t['id'],'sheet':f'library_{page+1:02}.jpg','shown_image':t['paths'][0].relative_to(ROOT).as_posix(),'total_views':len(t['paths'])})
    im.save(OUT/f'library_{page+1:02}.jpg',quality=90)
t=next(t for t in rows if t['stage']=='GEN');im=Image.new('RGB',(1600,400),(23,43,42));d=ImageDraw.Draw(im)
d.text((20,12),'Actual Unreal factory proof | Same physical state, three AR conditions | seed 20261204',font=font(25),fill='#eadfcb')
for j,p in enumerate(t['paths']):
    with Image.open(p) as src:thumb=ImageOps.contain(src.convert('RGB'),(520,293))
    im.paste(thumb,(j*533+6,60));d.text((j*533+10,360),['No AR','Registered 3D reference','Misaligned 3D reference'][j],font=font(20),fill='#d4bc8e')
im.save(OUT/'factory_proof.jpg',quality=93)
(OUT/'index.json').write_text(json.dumps({'note':'Derivative first-view overview only; source hashes and all views remain in the validated datasets.','tasks':index},indent=2))
print('Saved four library sheets, a three-view proof sheet and task index:',OUT)
