"""Offline image bookkeeping. Reviews are explicit; this module never auto-approves."""
from pathlib import Path
import json,hashlib,math
from PIL import Image,ImageDraw,ImageFont
import stage7_factory as factory
import stage7_reference as reference
import stage6cd_reference as cd
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'Saved/ARAssemblyGuard/Stage7'/factory.OUTPUT_REVISION;DATA=ROOT/'Dataset/Stage6E'/factory.OUTPUT_REVISION
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def record(k):
    r=read(OUT/'records'/(k+'.json'));assert r['definition_sha256']==factory.digest(factory.FRAMES[k]),(k,'stale capture definition')
    assert sha(r['image'])==r['png']['sha256'];assert r['state_restored']
    with Image.open(r['image']) as im:assert im.size==(1600,900);im.verify()
    return r
def records(t):return [record(k) for k in t['images']]
def bindings(t,rs,answer):return {'task_sha256':factory.digest(t),'image_sha256':[r['png']['sha256'] for r in rs],'answer_sha256':factory.digest(answer)}
def review(notes):
    p=OUT/'visual_reviews.json';reviews=read(p) if p.exists() else {}
    for t in factory.TASKS:
        if t['family'] not in notes:continue
        rs=records(t);result=reference.calculate(t,rs)
        reviews[t['family']]={**bindings(t,rs,result['reference_answer']),'status':'pass','method':'Direct full-resolution visual inspection against the question and independently calculated answer','notes':notes[t['family']]}
    write(p,reviews)
def proof_gate(notes):
    demos=[];folder=DATA/'comparisons';folder.mkdir(parents=True,exist_ok=True)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',28)
    for kind,note in notes.items():
        a=record('before_'+kind);b=record('proof_'+kind)
        assert a['camera']==b['camera'];assert cd.physical(a['physical_state'])==cd.physical(b['physical_state'])
        im=Image.new('RGB',(3200,952),(18,24,32));d=ImageDraw.Draw(im)
        d.text((20,10),kind+' | BEFORE: original surroundings',font=font,fill='white');d.text((1620,10),'AFTER: procedural complexity upgrade',font=font,fill='white')
        im.paste(Image.open(a['image']).convert('RGB'),(0,52));im.paste(Image.open(b['image']).convert('RGB'),(1600,52))
        p=folder/(kind+'_before_after.png');im.save(p)
        demos.append({'demonstration':kind,'image':b['image'],'sha256':b['png']['sha256'],'before_image':a['image'],'before_sha256':a['png']['sha256'],
                      'camera_identical':True,'underlying_equipment_identical':True,'notes':note,'comparison':str(p)})
    assert len(demos)==6
    sheet=Image.new('RGB',(1600,476*6),(18,24,32))
    for n,d in enumerate(demos):sheet.paste(Image.open(d['comparison']).resize((1600,476)),(0,476*n))
    sheet.save(DATA/'complexity_comparison_contact_sheet.png')
    write(OUT/'visual_complexity_gate.json',{'passed':True,'demonstrations':demos,'scope':'Proof that complexity is visibly implemented; individual task answerability requires separate full-resolution review.',
      'limitations':['Procedural fictional fixtures, not photorealistic aircraft hardware.','Combined fault view requires an unobstructed supplementary capture for hidden evidence.','Aviation comparison includes a normal-to-glare lighting change.']})
