"""Offline hash-bound visual review; no implicit validation from successful rendering."""
from pathlib import Path
import json,hashlib,math
from PIL import Image,ImageDraw,ImageFont
import ar4_spec as s,ar4_plan as p,ar4_reference as ref
from stage7_factory import digest
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,indent=2),encoding='utf-8')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def record(name):
    f=p.FRAMES[name];r=read(s.OUT/'records'/(f['key']+'.json'))
    assert r['definition_sha256']==digest(f) and r['state_restored']
    assert sha(r['image'])==r['png']['sha256']
    with Image.open(r['image']) as im:assert im.size==(1600,900);im.verify()
    return r
def binding(t,rs,result):return {'task_sha256':digest(t),'image_sha256':[r['png']['sha256'] for r in rs],'answer_sha256':digest(result['reference_answer'])}
def approve(notes):
    path=s.OUT/'visual_reviews.json';reviews=read(path) if path.exists() else {}
    for t in p.TASKS:
        if t['family'] not in notes:continue
        rs=[record(n) for n in t['frames']];result=ref.calculate(t,rs)
        reviews[t['family']]={**binding(t,rs,result),'status':'pass','method':'Direct full-resolution visual review against actual question and independently derived answer','notes':notes[t['family']]}
    write(path,reviews)
def contact(names,path,columns=2,width=800):
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20);height=int(width*9/16)+34
    im=Image.new('RGB',(columns*width,math.ceil(len(names)/columns)*height),(16,22,30));d=ImageDraw.Draw(im)
    for n,name in enumerate(names):
        r=record(name);x=n%columns*width;y=n//columns*height
        image=Image.open(r['image']).convert('RGB');image.thumbnail((width,height-34));im.paste(image,(x,y+34));d.text((x+7,y+5),name,font=font,fill='white')
    Path(path).parent.mkdir(parents=True,exist_ok=True);im.save(path)
def proof_gate(notes):
    rows=[]
    for name,note in notes.items():
        r=record(name);rows.append({'frame':name,'image':r['image'],'image_sha256':r['png']['sha256'],'notes':note})
    assert len(rows)>=10
    write(s.OUT/'proof_gate.json',{'passed':True,'method':'Actual full-resolution proof review','proofs':rows,
      'scope':'Capability proof only. Every task and supplemental view still requires separate question-specific validation.',
      'corrections':['Stronger multi-mesh ghost material replaces faint initial proof captures under new frame IDs.','PCB spares removed from board view; fixed pad numbering and local illumination added.','Glare-only lamp activation is ambiguous: paired normal-light reference required.']})
    contact(list(notes),s.DATA/'proof_contact_sheet.png')
