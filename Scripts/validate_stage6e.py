"""Export only hash-bound reviewed tasks; offline, no model evaluation."""
import collections,json,sys
from PIL import Image,ImageDraw,ImageFont
import stage7_factory as plan
import stage7_reference as ref
import stage7_review_tools as v
from validate_stage6cd import project
ROOT,OUT,DATA=v.ROOT,v.OUT,v.DATA

def preserve():
    old=v.read(OUT/'protected_before.json');exceptions=v.read(OUT/'resume_preservation_exception.json')['files'] if (OUT/'resume_preservation_exception.json').exists() else {}
    changed=[p for p,h in old.items() if v.sha(ROOT/p)!=exceptions.get(p,{}).get('resume_sha256',h)]
    assert not changed,changed
    return {'checked':len(old),'unchanged_from_initial':len(old)-len(exceptions),'unchanged_since_resume':len(old),'all_previous_dataset_files_unchanged':True,'exceptions':exceptions}

def contact_sheet():
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18);w,h=800,275
    im=Image.new('RGB',(w*2,h*16),(16,23,31));d=ImageDraw.Draw(im)
    for n,t in enumerate(plan.TASKS):
        x=n%2*w;y=n//2*h;d.text((x+8,y+8),t['family']+' | '+t['rule'],font=font,fill='white');tw=w//len(t['images'])
        for i,k in enumerate(t['images']):
            picture=Image.open(v.record(k)['image']).convert('RGB');picture.thumbnail((tw,225));im.paste(picture,(x+i*tw,y+40))
    im.save(DATA/'contact_sheet.png')

def export():
    reviews=v.read(OUT/'visual_reviews.json') if (OUT/'visual_reviews.json').exists() else {};inputs=[];inventory=[];pending=[];used={}
    for t in plan.TASKS:
        rs=v.records(t);result=ref.calculate(t,rs);review=reviews.get(t['family'],{});binding=v.bindings(t,rs,result['reference_answer'])
        valid=review.get('status')=='pass' and all(review.get(k)==val for k,val in binding.items())
        if not valid:pending.append(t['family'])
        paths=['images/'+__import__('pathlib').Path(r['image']).name for r in rs]
        coords=[{uid:{'world_cm':p['position_cm'],'projection':project(p['position_cm'],r['camera'])} for uid,p in r['physical_state'].get('parts',{}).items()} for r in rs]
        gt={'task_id':t['task_id'],'family':t['family'],'task_definition':t,'ordered_images':paths,**result,
          'captures':rs,'image_sha256':[r['png']['sha256'] for r in rs],'coordinates':coords,'seed_configurations':[r['sampled_configuration']['config'] for r in rs],
          'visual_review':review,'validation_status':'validated' if valid else 'pending','numeric_tolerance':t.get('tolerance'),
          'normalization':{'unordered_lists':'Order does not matter','identifiers':'Case-insensitive canonical IDs','numeric_reading':'Absolute tolerance specified per task','hidden_states':'Never score hidden underlying state as visible; use insufficient_evidence'},
          'ground_truth_separation':'This file is privileged audit data and is not included in model_inputs.json.'}
        v.write(DATA/'ground_truth'/(t['task_id']+'.json'),gt)
        if valid:inputs.append({'task_id':t['task_id'],'images':paths,'question':t['question'],'fictional_rules':t['fictional_rules'],'required_response_format':ref.response_format(t)})
        inventory.append({'family':t['family'],'task_id':t['task_id'],'status':gt['validation_status'],'environment':t['environment'],'difficulty':t['difficulty'],'images':paths,'reference_answer':result['reference_answer'],'answerability':result['answerability']})
        used.update(zip(t['images'],rs))
    budget=v.read(OUT/'render_budget.json');report={'stage':'6E + 7','revision':plan.OUTPUT_REVISION,'planned_tasks':32,'validated_tasks':32-len(pending),'pending':pending,
      'previous_validated_tasks':88,'cumulative_validated_tasks':88+32-len(pending),'unique_task_images':len(used),'proof_images':12,'capture_records':len(list((OUT/'records').glob('*.json'))),
      'render_attempts':len(budget['attempts']),'initial_render_budget':40,'flexible_budget_authorized':True,'preservation':preserve(),
      'environment_distribution':dict(collections.Counter(t['environment'] for t in plan.TASKS)),'difficulty_distribution':dict(collections.Counter(t['difficulty'] for t in plan.TASKS)),
      'inventory':inventory,'checks':['Actual Unreal 5.6.1 screenshots saved at 1600x900','PNG integrity and SHA256','Scene definition hash matches capture','Measured state remained stable during capture and restored afterward','Independent reference calculations','Question/answer/image hash-bound visual reviews','Opaque model-facing IDs and image names; explicit allowlist excludes answers and seeds','Earlier dataset bytes unchanged'],
      'limitations':['Fictional procedural training fixtures; not certified aviation equipment.','Render pixels may vary with Lumen and temporal antialiasing; scene configurations and reference answers are deterministic.','Geometric center-ray cover checks supplement direct image review; they do not model arbitrary full-image visibility.','One shared Stage5A material was saved at the previous session shutdown; its exact hash exception is recorded. Current defaults were audited and the current asset is preserved.','No AI evaluator or Stage8 work.']}
    v.write(DATA/'model_inputs.json',inputs);v.write(DATA/'manifest.json',report);v.write(DATA/'validation_report.json',report)
    contact_sheet();v.write(OUT/'checkpoint.json',{'validated':report['validated_tasks'],'pending':pending,'manifest_sha256':v.sha(DATA/'manifest.json'),'preservation':report['preservation']})
    print(json.dumps({k:report[k] for k in ['validated_tasks','pending','unique_task_images','render_attempts']}));return report
if __name__=='__main__':export()
