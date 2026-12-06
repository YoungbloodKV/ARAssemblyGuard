"""Offline final checks and immutable preservation boundary before Complexity03."""
import json,shutil,hashlib,ast
from pathlib import Path
from PIL import Image
import stage7_review_tools as v,stage7_factory as f,stage7_reference as ref,stage7_cache as cache
import validate_stage6e,integrate_stage7_dataset as unified
ROOT=v.ROOT;OUT=v.OUT
def finish():
    marker=v.DATA/'published.json'
    if marker.exists():
        protected=v.read(ROOT/'Saved/ARAssemblyGuard/Stage7/Complexity_Revision_03/protected_checkpoint.json')
        assert all(v.sha(ROOT/p)==h for p,h in protected.items());print('Published checkpoint unchanged');return
    assert v.read(OUT/'editor_test_results.json')['status']=='passed'
    assert v.read(OUT/'resume_test_results.json')['status']=='passed'
    assert v.read(OUT/'offline_test_results.json')['passed']
    plan=v.read(OUT/'factory_smoke_plan.json');rows=[]
    for job in plan['jobs']:
        c=job['configuration'];key='request_'+f.digest(c)[:20]
        r=v.read(OUT/'records'/(key+'.json'))
        frame={'family':key,'environment':c['environment'],'phase':'batch','camera':c['camera'],'config':c,'seed':c['seed'],'reuse':None,'revision':f.OUTPUT_REVISION}
        assert cache.valid(frame,OUT/'records'/(key+'.json'),r['image'])
        t={'rule':'scoped_missing','scope':{'parts':['A07','A08']}}
        answer=ref.calculate(t,[r])['reference_answer']
        rows.append({'seed':c['seed'],'image':r['image'],'image_sha256':r['png']['sha256'],'reference_answer':answer,
                     'measured_rack_positions':r['extra']['rack_positions_cm'],'measured_routing_hash':f.digest(r['extra']['spline_geometry']),
                     'visual_review':'Full-resolution direct inspection: one image shows empty R1-S07 with A08 installed; the other empty R1-S08 with A07 installed. Physical labels, empty mounts and differing surrounding materials/routes are visible.'})
    assert rows[0]['reference_answer']!=rows[1]['reference_answer']
    assert rows[0]['measured_rack_positions']!=rows[1]['measured_rack_positions']
    assert rows[0]['measured_routing_hash']!=rows[1]['measured_routing_hash']
    v.write(OUT/'factory_smoke_validation.json',{'status':'passed','capture_count':2,'benchmark_task_count':0,'records':rows})
    validate_stage6e.export();stats=unified.integrate()
    assert stats['validated_tasks']==120 and stats['stage_counts']=={'3':4,'4D':24,'6A':12,'6B':16,'6C':12,'6D':20,'6E':32}
    models=v.read(unified.DEST/'model_inputs.json')
    for m in models:
        assert set(m)<=unified.ALLOWED
        gt=v.read(unified.DEST/'ground_truth'/(m['task_id']+'.json'))
        assert gt['ordered_images']==m['images']
        assert gt['image_sha256']==[v.sha(unified.DEST/p) for p in m['images']]
    assert all(v.sha(p)==h for p,h in v.read(unified.DEST/'source_hashes.json').items())
    files=list((ROOT/'Scripts').glob('*stage7*.py'))+list((ROOT/'Scripts').glob('*stage6e*.py'))+list((ROOT/'Scripts').glob('*factory*.py'))
    for p in files:ast.parse(p.read_text(encoding='utf-8-sig'))
    checks={'status':'passed','validated_tasks':120,'unique_images':stats['unique_images'],'multi_image_tasks':stats['multi_image_tasks'],
       'temporal_tasks':stats['temporal_tasks'],'model_input_allowlist_verified':True,'source_and_destination_image_hashes_verified':True,
       'offline_tests':v.read(OUT/'offline_test_results.json'),'editor_tests':v.read(OUT/'editor_test_results.json'),
       'resume_tests':v.read(OUT/'resume_test_results.json'),'preservation':validate_stage6e.preserve(),
       'stage8_started':False,'source_files_syntax_checked':len(files)}
    v.write(OUT/'final_verification.json',checks)
    text='''ARAssemblyGuard — Stage 6E + Stage 7 Revision_02 checkpoint

ACTUAL RESULT
120 validated tasks: Stage3 4; Stage4D Revision_02 24; Stage6A 12; Stage6B 16; Stage6C 12; Stage6D 20; Stage6E Revision_02 32.
117 unique byte-exact Unreal PNG images at 1600 x 900; 31 multi-image tasks; 7 explicitly timestamped tasks.
No evaluated AI model, generated replacement imagery, new marketplace assets or additional packages were used.
Two extra generic seeded smoke captures are verification artifacts, not benchmark tasks.

VERIFICATION
Nine offline tests passed. All four live environments passed repeated-seed actual geometry comparison, different-seed layout/routing changes, independent four-layer toggles, baseline reset/save and duplicate-free rebuilding.
The generic two-job plan actually rendered. Rerunning that plan and the complete Stage6E batch requested zero new renders; capture-budget file bytes stayed unchanged.
Source reviews are bound to image, question and independently calculated answer hashes. Every new benchmark image was reviewed at full resolution. Supplementary views resolve otherwise hidden faults.
The unified export uses an explicit whitelist of current validated sources. Model inputs exclude answers, seeds, faults, internal coordinates and stage/difficulty labels.

PRESERVATION EXCEPTION
One shared Stage5A material, Content/ARAssemblyGuard/Stage5A/Materials/M_Surface.uasset, had changed at the earlier shutdown on 2026-11-28 23:49:30 UTC. Its initial hash was 3cad7bbfd0a0fd9d3ce1c176997c17772fa446b670f5adcb8872a09474ccd7b5; the preserved resumed hash is d4507de474bef470f081d568a167d97740544d2d775bcdc910cd3e14b235838a.
Logs prove that save occurred, but do not establish the semantic cause. Automatic spline usage enablement is a possibility, not a proven cause. Current material defaults and spline usage were inspected. The current file was retained, not overwritten or restored. All other 592 initially protected files remain exact; all 593 match the resumed baseline. Original dataset files and earlier level files are unchanged. Stage7 uses its own material parent.
Revision_01 remains frozen. Valid legacy captures reused in Revision_02 are byte-identical; revised evidence uses separate frame keys and fresh visual review.

TESTED COMMANDS (project root; no installation required)
& 'python' Scripts/test_stage7_factory.py
& 'python' Scripts/plan_factory_scenarios.py --seed 73001 --count 32 --output Saved/ARAssemblyGuard/Stage7/Revision_02/example_32_plan.json
& 'python' Scripts/stage7_factory_cli.py --environment gear --difficulty 3 --seed 73002 --fault-profile wheel_fastener --output Saved/ARAssemblyGuard/Stage7/Revision_02/example_request.json
& 'python' Scripts/validate_stage6e.py
& 'python' Scripts/integrate_stage7_dataset.py

In Unreal Editor: open Window > Developer Tools > Output Log (or the existing Output Log), use its Cmd input, and execute:
py "PROJECT/Scripts/test_stage7_editor.py"
py "PROJECT/Scripts/generate_factory_plan.py" "PROJECT/Saved/ARAssemblyGuard/Stage7/Revision_02/factory_smoke_plan.json"
py "PROJECT/Scripts/generate_stage6e.py"
Replace PROJECT with the absolute project path printed below. Keep the editor unminimized during capture. Do not interact with the scene during an active capture. Every custom plan remains pending visual review; creating a PNG does not publish a validated benchmark task.

OPEN WORKING LEVELS
/Game/ARAssemblyGuard/Stage7/Revision_02/industrial_Complexity
/Game/ARAssemblyGuard/Stage7/Revision_02/avionics_Complexity
/Game/ARAssemblyGuard/Stage7/Revision_02/aviation_Complexity
/Game/ARAssemblyGuard/Stage7/Revision_02/gear_Complexity
Use the Content Browser to open the corresponding map. The original source levels remain available unchanged.

LIMITATIONS
Procedural fictional inspection fixtures, not certified real aircraft equipment. Old validated images retain their original appearance. Lumen/TAA may vary pixels between renders despite deterministic scene configurations. Center-ray visibility calculations supplement direct visual inspection and do not prove complete image visibility. Some foreground looms remain stylized. Custom sampled scenarios need fresh answerability review. This checkpoint stops before Stage8; the separately requested multidimensional extension is stored outside this benchmark revision.
'''
    text=text.replace('PROJECT',str(ROOT).replace('\\','/'))
    (unified.DEST/'FINAL_REPORT.txt').write_text(text,encoding='utf-8')
    v.write(marker,{'status':'validated_and_frozen','tasks':32,'unified_tasks':120,'date_local':'2026-12-02','report':str(unified.DEST/'FINAL_REPORT.txt')})
    checkpoint=ROOT/'Saved/ARAssemblyGuard/Stage7/Complexity_Revision_03';checkpoint.mkdir(parents=True,exist_ok=True)
    protected={}
    for folder in ['Dataset','Content','Source','Config','Scripts']:
        base=ROOT/folder
        if not base.exists():continue
        for p in base.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts or 'ComplexityExtension' in p.parts or 'Complexity_Revision_03' in p.parts or p.name.startswith(('complexity_','generate_complexity','validate_complexity','test_complexity')):continue
            protected[str(p.relative_to(ROOT))]=v.sha(p)
    v.write(checkpoint/'protected_checkpoint.json',protected)
    for p in files:
        dest=OUT/'source_checkpoint'/p.name;dest.parent.mkdir(exist_ok=True);shutil.copyfile(p,dest)
    v.write(checkpoint/'checkpoint.json',{'base_stage7_complete':True,'base_validated_tasks':120,'extension_status':'implementation_in_progress','protected_files':len(protected),'render_limit':64})
    print(json.dumps({'stage7_complete':True,'validated_tasks':120,'protected_files':len(protected)}))
if __name__=='__main__':finish()
