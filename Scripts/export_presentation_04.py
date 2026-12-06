"""Copy existing validated evidence; create presentation-only layouts, never alter originals."""
import hashlib,json,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Presentation/Final_04'
groups=[('01_registration','x_37e2f4ca8576fff7e2d6'),('02_angled_pcb','x_98a5d93edada2c661d0d'),
 ('03_mechanical','x_92531085999dc6be49ae'),('04_connector','u_071d7b4f51103886372f'),
 ('05_optical_uncertainty','x_463882849e5ab9f0db60'),('06_temporal','u_1e22312baeda8193c1fc'),
 ('07_industrial_wide_detail','u_7c0a5c3acab0a9f5ea94')]
def main():
    if OUT.exists():raise ValueError('Presentation revision exists; do not overwrite')
    OUT.mkdir(parents=True)
    audit=json.loads((ROOT/'Saved/ARAssemblyGuard/Visual_Diversity_04/audit.json').read_text())
    images={r['number']:r for r in audit['images']};tasks={r['id']:r for r in audit['tasks']}
    rows=[];tiles=[]
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    for label,uid in groups:
        task=tasks[uid];folder=OUT/label;folder.mkdir();assets=[]
        for index,num in enumerate(task['images']):
            record=images[num];src=ROOT/record['original'];dst=folder/f'view_{index+1:02}.png'
            shutil.copy2(src,dst);assert hashlib.sha256(dst.read_bytes()).hexdigest()==record['sha256']
            assets.append({'file':dst.relative_to(OUT).as_posix(),'original_image':record['original'],'sha256':record['sha256'],'view_index':index,'timestamp_ms':task['timestamps'][index] if task['timestamps'] else None})
            tile=Image.new('RGB',(640,400),'#0d1d26');im=Image.open(src).convert('RGB');im.thumbnail((640,360));tile.paste(im,(0,0));ImageDraw.Draw(tile).text((10,368),label+f' | view {index+1}',font=font,fill='white');tiles.append(tile)
        rows.append({'group':label,**task,'presentation_assets':assets,'evidence_status':'Existing validated benchmark evidence; unchanged bytes','review':'Full-resolution inspection and existing reference checked; no new task/reference created'})
    sheet=Image.new('RGB',(1920,((len(tiles)+2)//3)*400),'#0d1d26')
    for i,tile in enumerate(tiles):sheet.paste(tile,((i%3)*640,(i//3)*400))
    sheet.save(OUT/'contact_sheet.jpg',quality=90)
    (OUT/'manifest.json').write_text(json.dumps({'schema':'aag.presentation.v1','new_renders':0,'new_tasks':0,'original_images':sum(len(r['images']) for r in rows),'contact_sheet':'Presentation-only resized layout, not model evidence','groups':rows},indent=2),encoding='utf-8')
    (OUT/'README.md').write_text('# Presentation evidence, revision 04\n\nSeven curated comparisons, 16 byte-identical original Unreal PNGs. `manifest.json` records IDs, original paths, ordered views, full questions/rules and verified answers. This folder includes answers and must not be sent wholesale to a model. The contact sheet is a presentation-only layout; use original PNGs for evaluation. No new screenshots or benchmark tasks were generated. Existing validation is retained.\n',encoding='utf-8')
    print(json.dumps({'groups':len(rows),'originals':len(tiles),'new_renders':0}))
if __name__=='__main__':main()
