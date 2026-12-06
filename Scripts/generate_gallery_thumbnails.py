"""Build display-only selected-view derivatives. Originals and model inputs are untouched.

Development utility: uses existing Pillow; no package installation. Prebuilt derivatives ship.
"""
import hashlib
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Backend.catalog import Catalog,ROOT,sha


def main():
    from PIL import Image
    target=ROOT/'Frontend/studio/public/thumbnails';target.mkdir(parents=True,exist_ok=True)
    selection=target.parent/'preview_selection.json'
    selected=json.loads(selection.read_text(encoding='utf-8')) if selection.exists() else {}
    rows={};files={}
    for task in Catalog().tasks.values():
        index=selected.get(task['id'],{}).get('view_index',0)
        if not isinstance(index,int) or not 0<=index<len(task['paths']):raise ValueError('Invalid selected preview view')
        source=task['paths'][index];digest=sha(source);name=digest[:24]+'.jpg';out=target/name
        with Image.open(source) as original:
            size=original.size;thumbnail=original.convert('RGB');thumbnail.thumbnail((480,270),Image.Resampling.LANCZOS)
            thumbnail.save(out,format='JPEG',quality=82,optimize=True)
        if sha(source)!=digest:raise RuntimeError('Original evidence changed during thumbnail build')
        rows[task['id']]={'url':'/thumbnails/'+name,'source_sha256':digest,'view_index':index}
        files[name]={'bytes':out.stat().st_size,'dimensions':list(thumbnail.size),'source_dimensions':list(size),'sha256':sha(out)}
    manifest={'schema':'aag.display-thumbnails.v1','usage':'Display only. AI requests, zoom and verification use the original PNG files.',
              'tasks':rows,'files':files,'tasks_count':len(rows),'unique_thumbnails':len(files),'bytes':sum(x['bytes'] for x in files.values())}
    (target.parent/'thumbnail_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps({k:manifest[k] for k in ['tasks_count','unique_thumbnails','bytes']}))


if __name__=='__main__':main()
