"""Offline export and hash-bound review checks. No model inference or evaluator."""
from pathlib import Path
import json,hashlib,collections,sys
from PIL import Image,ImageDraw,ImageFont
import stage6_plan as plan
import stage6_reference as ref
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Saved/ARAssemblyGuard/Stage6'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf-8')
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def preserve():
    old=read(OUT/'protected_before.json');bad=[p for p,h in old.items() if not (ROOT/p).exists() or sha(ROOT/p)!=h]
    assert not bad,bad
    return {'files_checked':len(old),'unchanged':True}
def bindings(t,r,result):return {'image_sha256':r['png']['sha256'],'question_sha256':digest([t['question'],t['fictional_rules']]),'reference_answer_sha256':digest(result['reference_answer']),'task_definition_sha256':digest(t)}
def record_reviews(stage,notes):
    p=OUT/('visual_reviews_'+stage+'.json');reviews=read(p) if p.exists() else {}
    for t in plan.tasks(stage):
        if t['family'] not in notes:continue
        r=read(OUT/'records'/(plan.image_key(t)+'.json'));result=ref.calculate(t,r)
        reviews[t['family']]={**bindings(t,r,result),'reviewer':'Codex direct full-resolution image inspection, not evaluated-model output','status':'pass','notes':notes[t['family']]}
    write(p,reviews)
def contact(stage,tasks,records):
    cols=3;w,h=480,308;im=Image.new('RGB',(cols*w,((len(tasks)+cols-1)//cols)*h),(22,27,35));d=ImageDraw.Draw(im)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
    for n,t in enumerate(tasks):
        p=Path(records[t['family']]['image']);tile=Image.open(p).convert('RGB');tile.thumbnail((480,270));x=n%cols*w;y=n//cols*h
        im.paste(tile,(x,y+30));d.text((x+10,y+7),t['family']+' | '+t['rule'],font=font,fill='white')
    im.save(ROOT/('Dataset/Stage6'+stage+'/contact_sheet.png'))
def export(stage):
    folder=ROOT/('Dataset/Stage6'+stage);reviews=read(OUT/('visual_reviews_'+stage+'.json')) if (OUT/('visual_reviews_'+stage+'.json')).exists() else {}
    ts=plan.tasks(stage);inputs=[];inventory=[];records={};pending=[];passed=[];seen={}
    for t in ts:
        r=read(OUT/'records'/(plan.image_key(t)+'.json'));records[t['family']]=r;p=Path(r['image'])
        assert sha(p)==r['png']['sha256']
        with Image.open(p) as im:assert im.size==(1600,900);im.verify()
        assert r['state_restored'] and 'Unreal' in r['execution']
        k=plan.image_key(t)
        if k not in seen:assert r['definition_sha256']==digest(t),(k,'stale capture definition');seen[k]=p
        result=ref.calculate(t,r);v=reviews.get(t['family'],{});valid=v.get('status')=='pass' and all(v.get(k)==h for k,h in bindings(t,r,result).items())
        (passed if valid else pending).append(t['family'])
        gt={'task_id':t['task_id'],'family':t['family'],'question':t['question'],'fictional_rules':t['fictional_rules'],
          'images':[p.name],'image_sha256':[sha(p)],'scenario':t,'actual_capture':r,**result,'visual_review':v,
          'validation_status':'validated' if valid else 'pending_visual_review','scope':t['scope'],
          'visibility_policy':'Only evidence within the stated question scope is scored. Hidden physical state is retained for audit and never substituted for visual evidence.',
          'numeric_tolerance':t.get('tolerance'),'canonical_answer_policy':{'identifiers':'Exact inventory IDs; case-insensitive comparison permitted','list_order':'Order irrelevant except explicit sequences','boolean_variants':{'true':['true','yes'],'false':['false','no']},'classification_variants':{'insufficient_evidence':['insufficient evidence','not verifiable','cannot determine']},'numbers':'Absolute tolerance only where specified; never infer hidden readings'},
          'seed_policy':'Seed recorded for deterministic configuration identity; no random variation is sampled by this scenario.'}
        write(folder/'ground_truth'/(t['task_id']+'.json'),gt)
        if valid:inputs.append({'task_id':t['task_id'],'images':['images/'+p.name],'question':t['question'],'fictional_rules':t['fictional_rules'],'required_response_format':ref.response_format(t)})
        inventory.append({'family':t['family'],'task_id':t['task_id'],'image':p.name,'status':gt['validation_status'],'reference_answer':result['reference_answer'],'difficulty':t['difficulty'],'comparison_group':t['comparison_group'],'execution':r['execution']})
    preservation=preserve();budget=read(OUT/'render_budget.json');unique=list({r['image']:r for r in records.values()}.values())
    report={'stage':'6'+stage,'planned_tasks':len(ts),'generated_tasks':len(records),'validated_tasks':len(passed),'validated':passed,'pending':pending,
      'unique_final_images':len(unique),'reused_final_images':sum(r['execution'].startswith('reused') for r in unique),'new_final_images':sum(not r['execution'].startswith('reused') for r in unique),
      'render_attempts':budget[stage],'render_limit':8 if stage=='A' else 16,'preservation':preservation,
      'difficulty_distribution':dict(collections.Counter(t['difficulty'] for t in ts)),
      'checks':['PNG decoder integrity and 1600x900','SHA256 capture/review binding','actual Unreal capture provenance','independent measured-state reference rules','question and reference hash review binding','actor-state restoration recorded','protected file hashes unchanged','explicit model-input field allowlist'],
      'limitations':['Synthetic fictional equipment only. No safety certification.','Visual review is qualitative; no evaluated AI predictions were used.','Seeds reproduce configuration, not guaranteed pixel-identical temporal antialiasing or Lumen output.','Restoration checks include actor states; material and lighting resets follow the source configure routines.'],
      'inventory':inventory}
    write(folder/'model_inputs.json',inputs);write(folder/'manifest.json',report);write(folder/'validation_report.json',report);contact(stage,ts,records)
    write(OUT/('stage'+stage+'_checkpoint.json'),{'validated_tasks':len(passed),'pending':pending,'manifest_sha256':sha(folder/'manifest.json'),'preservation':preservation})
    print(json.dumps({k:report[k] for k in ['stage','validated_tasks','pending','unique_final_images','render_attempts','preservation']}))
    return report
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'A')
