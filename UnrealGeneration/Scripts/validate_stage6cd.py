"""Offline C/D dataset export. Explicit visual reviews required for every task."""
from pathlib import Path
import json,hashlib,collections,sys,shutil
from PIL import Image,ImageDraw,ImageFont
import stage6cd_plan as plan
import stage6cd_reference as ref
import stage6cd_integrity
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'Saved/ARAssemblyGuard/Stage6CD'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,ensure_ascii=False),encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest()
def preserve():
    return stage6cd_integrity.check(ROOT)
def records(t):
    rs=[]
    for key in t['images']:
        r=read(OUT/'records'/(key+'.json'));r['timestamp_ms']=plan.FRAMES[key].get('timestamp_ms');rs.append(r)
    return rs
def bindings(t,rs,result):return {'image_sha256':[r['png']['sha256'] for r in rs],'task_definition_sha256':digest(t),'reference_answer_sha256':digest(result['reference_answer'])}
def review(stage,notes):
    p=OUT/('visual_reviews_'+stage+'.json');reviews=read(p) if p.exists() else {}
    for t in plan.benchmark_tasks(stage):
        if t['family'] not in notes:continue
        rs=records(t);result=ref.calculate(t,rs)
        reviews[t['family']]={**bindings(t,rs,result),'status':'pass','method':'Codex direct full-resolution inspection against question and deterministic answer; not evaluated-model predictions','notes':notes[t['family']]}
    write(p,reviews)
def project(point,camera):
    if not all(k in camera for k in ['location','forward','right','up','fov']):return None
    import math
    v=[p-o for p,o in zip(point,camera['location'])];dot=lambda b:sum(a*c for a,c in zip(v,b));z=dot(camera['forward'])
    if z<=0:return {'behind_camera':True}
    f=800/math.tan(math.radians(camera['fov']/2));x=800+f*dot(camera['right'])/z;y=450-f*dot(camera['up'])/z
    return {'pixel':[round(x,2),round(y,2)],'within_frame':0<=x<1600 and 0<=y<900,'geometric_projection_only':True}

def conditions(r):
    s=r['physical_state'];e=r['extra']
    return {'camera':r['camera'],'lighting_readback':s.get('lighting',s.get('scene_lighting')),
            'background_visible_readback':e.get('background_visible'),
            'occluders_readback':e.get('occluders',s.get('occlusion')),
            'ar_visibility_readback':s.get('ar'),
            'ar_claim_readback':e.get('aviation_claim'),'overlays_readback':e.get('overlays')}
def sheet(stage,ts):
    w,h=540,194;cols=2;out=Image.new('RGB',(w*cols,h*((len(ts)+cols-1)//cols)),(19,24,31));d=ImageDraw.Draw(out);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
    for i,t in enumerate(ts):
        x=i%cols*w;y=i//cols*h;d.text((x+6,y+5),t['family']+' | '+t['rule'],fill='white',font=font)
        keys=t['images'];tw=w//len(keys)
        for n,k in enumerate(keys):
            r=read(OUT/'records'/(k+'.json'));im=Image.open(r['image']).convert('RGB');im.thumbnail((tw,150));out.paste(im,(x+n*tw,y+32));stamp=plan.FRAMES[k].get('timestamp_ms')
            if stamp is not None:d.text((x+n*tw+4,y+172),str(stamp)+' ms',fill='white',font=font)
    out.save(ROOT/('Dataset/Stage6'+stage+'/contact_sheet.png'))
def export(stage):
    if stage=='C' and (OUT/'protected_stage6c.json').exists():
        # Stage C is finalized. A rerun is an integrity verification, never a rewrite.
        preserve();reviews=read(OUT/'visual_reviews_C.json')
        for t in plan.benchmark_tasks('C'):
            rs=records(t);result=ref.calculate(t,rs);v=reviews[t['family']]
            assert all(v.get(k)==h for k,h in bindings(t,rs,result).items())
            assert all(sha(r['image'])==r['png']['sha256'] for r in rs)
        report=read(ROOT/'Dataset/Stage6C/validation_report.json');print('Stage6C finalized: 12 tasks verified without rewriting.');return report
    folder=ROOT/('Dataset/Stage6'+stage);(folder/'images').mkdir(parents=True,exist_ok=True);reviews=read(OUT/('visual_reviews_'+stage+'.json')) if (OUT/('visual_reviews_'+stage+'.json')).exists() else {}
    ts=plan.benchmark_tasks(stage);inputs=[];inventory=[];pending=[];sequence=[];used={}
    for t in ts:
        rs=records(t);paths=[]
        for key,r in zip(t['images'],rs):
            f=plan.FRAMES[key];assert r['definition_sha256']==digest(f),(key,'stale definition')
            p=Path(r['image']);assert sha(p)==r['png']['sha256'];assert r['state_restored'] and 'Unreal' in r['execution']
            with Image.open(p) as im:assert im.size==(1600,900);im.verify()
            dest=folder/'images'/plan.image_name(f)
            if dest.resolve()!=p.resolve():
                if not dest.exists():shutil.copyfile(p,dest)
                assert sha(dest)==sha(p)
            paths.append('images/'+dest.name);used[key]=r
        times=[r['timestamp_ms'] for r in rs]
        if any(t is not None for t in times):assert all(t is not None for t in times) and all(a<b for a,b in zip(times,times[1:]))
        result=ref.calculate(t,rs);v=reviews.get(t['family'],{});valid=v.get('status')=='pass' and all(v.get(k)==h for k,h in bindings(t,rs,result).items())
        if not valid:pending.append(t['family'])
        same_states=[ref.physical(r['physical_state']) for r in rs];changes=[]
        for n,(a,b) in enumerate(zip(same_states,same_states[1:])):
            changed={section:[uid for uid in a[section] if a[section][uid]!=b[section].get(uid)] for section in a}
            changes.append({'image_pair':[n+1,n+2],'changed_ids_by_section':changed,'physical_equal':a==b})
        projections=[{uid:project(p['position_cm'],r['camera']) for uid,p in r['physical_state'].get('parts',{}).items()} for r in rs]
        gt={'task_id':t['task_id'],'family':t['family'],'task_definition':t,'ordered_images':paths,'timestamps_ms':times,'actual_captures':rs,'image_sha256':[r['png']['sha256'] for r in rs],
          **result,'physical_transitions':changes,'image_space_coordinates':projections,'same_state_multiview_verified':all(x==same_states[0] for x in same_states[1:]) if t.get('same_state') else None,
          'sequence_completeness':'All requested samples captured; no behavior between samples specified.','seed':66001,'seed_policy':'Fully specified deterministic configurations; no random variation sampled.',
          'visual_review':v,'validation_status':'validated' if valid else 'pending','numeric_tolerances':t.get('tolerances',t.get('tolerance')),
          'answer_normalization':{'component_ids':'Canonical inventory IDs; case-insensitive aliases permitted','unordered_lists':'Order irrelevant','ordered_states':'Match image/timestamp order exactly','booleans':'true/on/illuminated or false/off/inactive for indicator-state fields','insufficient_evidence':['insufficient evidence','not verifiable','cannot determine'],'numeric':'Absolute tolerance in fictional instrument units; unspecified readings are not scored'},
          'evidence_rule':'Hidden physical states are audit data only; references classify insufficient evidence whenever requested observations are obstructed.'}
        write(folder/'ground_truth'/(t['task_id']+'.json'),gt)
        if valid:
            m={'task_id':t['task_id'],'images':paths,'question':t['question'],'fictional_rules':t['fictional_rules'],'required_response_format':ref.response_format(t)}
            if any(x is not None for x in times):m['timestamps_ms']=times
            inputs.append(m)
        inventory.append({'family':t['family'],'task_id':t['task_id'],'status':gt['validation_status'],'images':paths,'reference_answer':result['reference_answer'],'difficulty':t['difficulty'],'answerability':result['answerability'],'potential_synthetic_impact':result['potential_synthetic_impact'],'comparison_group':t.get('comparison_group')})
        sequence.append({'task_id':t['task_id'],'images':paths,'timestamps_ms':times,'camera_records':[r['camera'] for r in rs],'physical_transitions':changes,'comparison_group':t.get('comparison_group'),'same_state_required':t.get('same_state',False),
          'scene_conditions_by_image':[conditions(r) for r in rs],
          'condition_transitions':[{'image_pair':[n+1,n+2],'changed_condition_fields':[k for k in conditions(a) if ref.rounded(conditions(a)[k])!=ref.rounded(conditions(b)[k])]} for n,(a,b) in enumerate(zip(rs,rs[1:]))],
          'timestamps_are':'Explicit simulated samples, not elapsed wall-clock capture times; null means untimed ordered comparison.',
          'missing_readback_policy':'null marks a field unavailable in an older reused capture; do not infer a measurement from the requested configuration.'})
    budget=read(OUT/'render_budget.json');report={'stage':'6'+stage,'planned_tasks':len(ts),'generated_tasks':len(ts),'validated_tasks':len(ts)-len(pending),'pending':pending,'unique_images':len(used),
      'new_final_images':sum(plan.FRAMES[k]['stage']==stage and not plan.FRAMES[k]['reuse'] for k in used),'reused_images':sum(plan.FRAMES[k]['stage']!=stage or bool(plan.FRAMES[k]['reuse']) for k in used),
      'render_attempts':budget[stage],'combined_render_attempts':budget['C']+budget['D'],'combined_limit':40,'preservation':preserve(),'difficulty_distribution':dict(collections.Counter(t['difficulty'] for t in ts)),
      'same_state_multiview_tasks':sum(t.get('same_state',False) for t in ts),'insufficient_evidence_tasks':sum('insufficient' in x['answerability'] or x['answerability']=='partial_temporal_information' for x in inventory),
      'task_inventory':inventory,'checks':['Actual Unreal captures with source provenance','PNG integrity, SHA256 and 1600x900','Image and timestamp order','Actual read-back independent reference calculations','Hash-bound question/reference/full-resolution visual reviews','Same-state multi-view read-back equality where required','Physical changes kept separate from camera/light/AR/occluders','Model-input allowlist and opaque filenames','Recorded actor and equipment/lighting restoration','Prior datasets and original environments byte-unchanged; exact audited inter-session working-material save exceptions recorded'],
      'limitations':['Fictional mechanical and instrument specifications; no real aircraft certification.','Roadmap illustrations supplied later were treated as conceptual references, not rendered scene evidence or ground truth.','Occlusion ray tests support but do not replace direct image review.','Deterministic configurations and answers; pixel-identical Lumen/antialiasing renders not promised.','No continuous temporal frequency or unsampled crossing times inferred.','S_LOWER label is partly cropped by a wheel; TMP_011 supplies the complete socket vocabulary while the connection route remains visible.','Background indicators are outside the lamp close-up; unrelated panel lamps remain visible distractors.']}
    write(folder/'model_inputs.json',inputs);write(folder/'manifest.json',report);write(folder/'validation_report.json',report)
    if stage=='D':write(folder/'sequences.json',sequence)
    sheet(stage,ts);write(OUT/('checkpoint_'+stage+'.json'),{'validated_tasks':report['validated_tasks'],'pending':pending,'manifest_sha256':sha(folder/'manifest.json'),'preservation':report['preservation']})
    print(json.dumps({k:report[k] for k in ['stage','validated_tasks','pending','render_attempts','unique_images']}));return report
if __name__=='__main__':export(sys.argv[1] if len(sys.argv)>1 else 'C')
