"""Offline audit of actual captures and preservation. Never writes old datasets."""
import ast,collections,hashlib,json,struct,zlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import checkpoint_reference as ref
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Saved/ARAssemblyGuard/Checkpoint'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):Path(p).write_text(json.dumps(v,indent=2,allow_nan=False),encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
# Reuse the proven pure PNG integrity checker without importing Unreal.
tree=ast.parse((ROOT/'Scripts/generate_test_cases.py').read_text())
checknode=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='check_png')
ns={'Path':Path,'struct':struct,'zlib':zlib,'SIZE':(1600,900),'sha':sha}
exec(compile(ast.Module(body=[checknode],type_ignores=[]),'<existing PNG checker>','exec'),ns)
png_check=ns['check_png']

def main():
    before=read(OUT/'protected_before.json')
    changed=[p for p,h in before.items() if not (ROOT/p).exists() or sha(ROOT/p)!=h]
    assert not changed,changed
    scripts=sorted((ROOT/'Scripts').glob('*checkpoint*.py'))
    for p in scripts:ast.parse(p.read_text(encoding='utf-8-sig'))
    datasets=[]
    for rel,key,n in [('Dataset','cases',4),('Dataset/Stage4/Revision_02','tasks',24)]:
        folder=ROOT/rel;m=read(folder/'manifest.json');rows=m[key];assert len(rows)==n
        inputs=read(folder/'model_inputs.json');assert len(inputs)==n
        for task,mi in zip(rows,inputs):
            p=folder/task['image'];pg=png_check(p);assert pg['sha256']==task.get('image_sha256',task.get('sha256'))
            gt=folder/task['ground_truth'];assert gt.exists();read(gt)
            if 'ground_truth_sha256' in task:assert sha(gt)==task['ground_truth_sha256']
            assert mi['image']==task['image']
            assert set(mi)<=set(['image','question','task_instructions','allowed_answer_format'])
        datasets.append({'path':str(folder),'tasks':n,'images_and_references_intact':True,'model_inputs_allowlist_passed':True})
    a5=read(ROOT/'Saved/ARAssemblyGuard/Stage5A/manifest.json')
    assert len(a5['baselines'])==12
    for b in a5['baselines']:assert png_check(b['image'])['sha256']==b['sha256']
    probes=read(OUT/'control_probe.json');assert len(probes)==4 and all(x['status']=='passed' for x in probes.values())
    reviews=read(OUT/'visual_reviews.json');environments={};renders=[]
    for kind,n in [('portable',1),('industrial',1),('avionics',3),('gear',3)]:
        folder=OUT/kind;inv=read(folder/'inventory.json');cap=read(folder/'images/verification_report.json');exe=read(folder/'execution.json')
        assert cap['status']==exe['status']=='complete' and cap['all_restored'] and len(cap['captures'])==n
        assert inv['double_build_same_actor_paths']
        states=[]
        for b in cap['captures']:
            p=folder/'images'/b['file'];pg=png_check(p);assert pg['sha256']==b['png']['sha256']
            r=read(folder/(p.stem+'.json'));assert r['png']['sha256']==pg['sha256']
            result=ref.classify(r['scene_state'],inv['rules']);assert result['answer']=='assembly_consistent',result
            review=reviews[kind+'/'+p.stem];assert review['sha256']==pg['sha256'] and review['status']=='passed_environment_baseline'
            states.append(r['scene_state']);renders.append({'environment':kind,'view':p.stem,'image':str(p),'sha256':pg['sha256'],'review':review})
        # Same physical assembly across front/shadow/detail views; lighting is independent.
        assert all(s==states[0] for s in states)
        mapfile=ROOT/'Content'/Path(inv['level'].replace('/Game/','')).with_suffix('.umap');assert mapfile.exists()
        environments[kind]={'level':inv['level'],'map_file':str(mapfile),'sha256':sha(mapfile),'actors':inv['actor_count'],
          'parts_by_kind':dict(collections.Counter(p['kind'] for p in inv['parts'].values())),
          'inventory':str(folder/'inventory.json'),'screenshots':n,'state_controls_verified':True,
          'lighting_and_camera_preserve_assembly':True,'fault_visual_verification':'pending_task_specific_renders'}
    # Explicit schemas support future single/pair/multiview/timestamp evidence without answer leakage.
    assert set(ref.model_input(['one.png','two.png'],'Compare the visible states.',[0,500]))=={'images','question','timestamps_ms'}
    matrix=capabilities();write(OUT/'capability_matrix.json',matrix)
    levels=[{'asset':'/Game/'+p.relative_to(ROOT/'Content').with_suffix('').as_posix(),'file':str(p),'sha256':sha(p)}
            for p in sorted((ROOT/'Content/ARAssemblyGuard').glob('*/*.umap'))]
    assert len(levels)==14
    write(OUT/'level_inventory.json',levels)
    assets={str(p.relative_to(ROOT)):sha(p) for p in (ROOT/'Content/ARAssemblyGuard').glob('Stage5[BCD]/*.umap')}
    assets.update({str(p.relative_to(ROOT)):sha(p) for p in scripts})
    write(OUT/'new_source_files.json',assets)
    descriptor=read(ROOT/'ARAssemblyGuard.uproject')
    project_audit={'descriptor':str(ROOT/'ARAssemblyGuard.uproject'),'engine_association':descriptor.get('EngineAssociation'),
      'cpp_modules':descriptor.get('Modules',[]),'source_folder_exists':(ROOT/'Source').exists(),
      'explicit_python_plugin_entry':[p for p in descriptor.get('Plugins',[]) if 'Python' in p['Name']],
      'python_actual_execution':'successful_in_Unreal_5.6.1',
      'note':'No Source folder or C++ module declaration found. Earlier C++ characterization cannot be confirmed. No conversion was performed; the descriptor matches its protected before hash.'}
    write(OUT/'project_audit.json',project_audit)
    report={'status':'passed_environment_checkpoint_with_documented_pending_capabilities','engine':'5.6.1','date':'2026-11-27',
      'actual_unreal_execution':True,'syntax_checked_scripts':[str(p) for p in scripts],
      'datasets':datasets,'current_benchmark_tasks':28,'superseded_stage4d_tasks_counted':False,'new_benchmark_tasks':0,
      'stage5a_preserved_baselines':12,'new_environment_baselines':8,'stage5c_stage5d_final_baselines':6,
      'essential_extra_gear_renders':3,'extra_render_reason':'Exposed wheel fasteners, separate hose sockets, remove overlapping hydraulic surfaces, widen overview framing.',
      'environments':environments,'preservation':{'files_checked':len(before),'all_unchanged':True,'changed':changed},
      'level_count':len(levels),'capture_integrity':'PNG CRC, full decompression, dimensions 1600x900 and saved SHA256 passed',
      'image_reviews':'All eight final images inspected at full resolution; hashes bound in visual_reviews.json',
      'unreal_control_tests':str(OUT/'control_probe.json'),'capability_matrix':str(OUT/'capability_matrix.json'),
      'screenshots':renders,'contact_sheet':str(OUT/'contact_sheet.png'),
      'stage6_readiness':'Ready for a small pilot using verified families. New fault-specific answerability and temporal renders still require review before benchmark publication.',
      'limitations':limitations(),'ai_evaluator_implemented':False,'dashboard_implemented':False,'playable_walkthrough_implemented':False}
    write(OUT/'validation_report.json',report)
    contact(renders)
    final_report(report,levels,matrix)
    newpaths=sorted([str(p.resolve()) for p in OUT.rglob('*') if p.is_file()]+[str((ROOT/p).resolve()) for p in assets])
    write(OUT/'files_inventory.json',{'new_files':newpaths,'pre_existing_files_modified':[],
      'this_inventory':str(OUT/'files_inventory.json'),'note':'Transient engine logs/cache files are outside this deliverable inventory.'})
    print(json.dumps({'status':report['status'],'tasks':28,'new_images':8,'protected_files':len(before),'unchanged':True,'levels':len(levels),'report':str(OUT/'FINAL_CHECKPOINT_REPORT.txt')},indent=2))

def limitations():return [
 'The current project has no Source folder or C++ Modules entry. Earlier C++ characterization cannot be confirmed. The descriptor is unchanged; no conversion, C++ creation or deletion was performed.',
 'No aircraft rack reference image was attached; only the checkpoint text was supplied. Procedural design reuses the existing equipment style.',
 'Stage5B had no implementation or separate detailed specification. Two minimal essential portable/industrial fixtures were completed from the checkpoint scope.',
 'New assets are simplified procedural training geometry, not certified aircraft assemblies or engineering simulations. Cables are segmented routes; no cable physics, flex deformation, threading or connector insertion mechanics.',
 'The six final 5C/5D images verify nominal geometry and camera/shadow coverage. Fault controls passed live scene-data tests; individual fault questions have not been rendered or validated.',
 'Some cables overlap and obscure small endpoint IDs. Gear overview connector labels have limited contrast; use close inspection/multiple views and mark unreadable evidence insufficient.',
 'Small-defect support covers discrete small fastener omissions/orientations only. Cracks, dents and material damage are not implemented.',
 'Timestamp and flashing functions passed live actor-state tests, but no temporal/flashing image sequence was rendered. No temporal benchmark completeness is claimed.',
 'Existing Stage5A combined-indicator rules are documented and controls independent; a combined-logic benchmark export is pending.',
 'No single gear view proves all wheel fasteners present: opposite wheel faces require different views. The detail view intentionally crops wheels and upper bracket.',
 'UE reported revision-control checkout warnings for new maps, then saved locally successfully. No commit or remote synchronization was attempted.',
 'Lumen/noise and GPU rendering are not promised pixel-identical on reruns. Scene configurations, identifiers and fictional rules are deterministic.',
 'Existing 5A/Stage3/Revision02 visual reviews were audited from their saved evidence and hashes; those completed scenes were not rebuilt or rerendered.']

def capabilities():
    # V=visually verified example; R=implemented scene control, task render pending; P=planned only.
    rows=[
 ('Object identification','original expanded infrastructure aviation portable industrial avionics gear','','Readable component IDs in existing tasks and new baselines.'),
 ('Component counting','expanded infrastructure aviation','portable industrial avionics gear','Existing bolts/connectors/support counts; new scene counts available from inventory.'),
 ('Spatial reasoning','original infrastructure','expanded aviation portable industrial avionics gear','Existing T1 spatial task; new nominal transforms recorded.'),
 ('AR target verification','original infrastructure aviation','expanded portable industrial avionics gear','Existing correct/incorrect targets; new AR control passed live probe, not rendered.'),
 ('Missing component detection','original','expanded portable industrial avionics gear','Stage3 missing B is rendered; new removals verified in scene data.'),
 ('Incorrect component orientation','','expanded portable industrial avionics gear','Independent rotation and explicit 5-degree fictional tolerance; image tests pending.'),
 ('Incorrect connection detection','','expanded portable industrial avionics gear','Wrong endpoints and disconnected plugs checked against actual geometry.'),
 ('Cable tracing','','expanded infrastructure portable industrial avionics gear','Baseline paths visible; full endpoint-tracing questions need dedicated evidence review.'),
 ('Small defect detection','','expanded portable industrial avionics gear','Small removable fasteners only; cracks/dents pending implementation.'),
 ('Multiple simultaneous faults','','aviation portable industrial avionics gear','Combined missing/position/connection violations measured; task screenshots pending.'),
 ('Active versus inactive lamps','aviation','portable industrial avionics','5A paired inactive colored lenses versus emissive lamps visually verified.'),
 ('Reflected versus actual lights','aviation','','Existing real Lumen paired reflection verification.'),
 ('Glare interference','aviation','','Existing reflective/glare baselines verified.'),
 ('Low-light inspection','aviation','portable industrial avionics gear','5A rendered; new low-light state invariance probed, not rendered.'),
 ('Shadow versus missing component','','aviation portable industrial avionics gear','Shadow views rendered without removal; matched missing-part task pair pending.'),
 ('Analog gauge interpretation','aviation','','Three read-back needle scales verified in 5A.'),
 ('Switch and button recognition','aviation','','Existing UP/DOWN and pressed/released geometry visually verified.'),
 ('Combined indicator logic','','aviation portable industrial avionics','Independent states and fictional rules; benchmark rule selection and export pending.'),
 ('Conflicting visual evidence','infrastructure','aviation','R2 power/status contradiction variants verified.'),
 ('Hazard warning recognition','infrastructure','','R2 warning association and explicit synthetic access rules.'),
 ('Visual distractions','','aviation portable industrial avionics gear','Unrelated lamps or independent distraction prop; dedicated questions pending.'),
 ('Partial occlusion','infrastructure aviation','portable industrial avionics gear','Existing HZ007/AV012 evidence; new occluder control probed.'),
 ('Insufficient evidence','infrastructure','aviation portable industrial avionics gear','HZ007 hidden requested status verified; new viewpoints need per-question review.'),
 ('Before-and-after comparison','aviation','portable industrial avionics gear','Eight existing 5A comparison groups; new state restoration and input schema ready.'),
 ('Multiple-camera evidence','aviation avionics gear','original expanded infrastructure portable industrial','Verified multiple views of same states; no new benchmark questions.'),
 ('Timestamped temporal reasoning','','portable industrial avionics','Timestamped frame-state API and model-input allowlist tested; rendered sequence pending.'),
 ('Flashing versus steady indicators','','portable industrial avionics','1000ms 50% duty actor-state probe passed; visual sequence pending.'),
 ('Synthetic impact classification','infrastructure','expanded aviation portable industrial avionics gear','Existing R2 synthetic impact; new reference rules classify scene-data violations only.')]
    result=[]
    for i,(name,visual,ready,note) in enumerate(rows,1):
        v=visual.split();r=ready.split();result.append({'id':i,'family':name,
          'environments':{e:('V' if e in v else 'R' if e in r else '-') for e in ['original','expanded','infrastructure','aviation','portable','industrial','avionics','gear']},
          'implemented':bool(v or r),'visually_verified_example':bool(v),'automation_ready':bool(v or r),
          'pending':not bool(v),'scope_and_pending_details':note})
    return {'legend':{'V':'At least one rendered and reviewed example; not every possible task validated','R':'Implemented/configurable; task-specific visual verification pending','-':'Not claimed'},'families':result}

def contact(renders):
    im=Image.new('RGB',(1920,700),(16,24,33));d=ImageDraw.Draw(im)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    d.text((20,12),'ARAssemblyGuard / Checkpoint: Stage 5B, 5C and 5D',font=font,fill='white')
    for i,r in enumerate(renders):
        x=(i%4)*480;y=60+(i//4)*310
        with Image.open(r['image']) as p:im.paste(p.convert('RGB').resize((472,266),Image.Resampling.LANCZOS),(x+4,y))
        d.text((x+12,y+272),r['environment'].upper()+' / '+r['view'],font=small,fill=(190,220,238))
    d.text((20,678),'Nominal environment verification only. Full-resolution images and review limitations are listed in the report.',font=small,fill=(180,190,200))
    im.save(OUT/'contact_sheet.png')

def final_report(r,levels,matrix):
    lines=['ARAssemblyGuard - COMPLETE PROJECT CHECKPOINT','27 November 2026 | Unreal Engine 5.6.1','',
      'Actual execution: four new environments saved in Unreal; eight final 1600 x 900 PNGs verified. Six are Stage5C/5D views.',
      'Three additional gear renders were essential corrections; no extra benchmark tasks were generated.',
      'Current validated benchmark: 28 tasks = 4 Stage3 + 24 Stage4D Revision_02. Superseded first Stage4D and verification baselines excluded.',
      'Preservation: all 271 pre-existing files match their before hashes, including prior maps, datasets, scripts, settings and Stage5A evidence.','',
      'STAGE STATUS',
      '1/2: Connection script and original 313-actor Prototype_Panel preserved. Actual checkout has no Source folder or C++ module declaration; earlier C++ characterization cannot be confirmed. Python executed successfully in UE5.6.1.',
      '3: Four saved screenshots, reference JSON and answer-free model inputs remain intact.',
      '4A: Expanded cabinet complete (507 actors); D auxiliary module, E sockets/plug, F six bolts, G cable assembly.',
      '4B/4C: Two existing imported merged Static Mesh models retained. Infrastructure has 19 spatial anchors and five inspection views; supports P1-P4 and cable sections C1-C4.',
      '4D: Revision_02 retains 24 validated tasks. Older 16-task revision is superseded, not an additional benchmark.',
      '5A: Complete existing 557-actor instrumentation scene: 12 lamps, 3 gauges, 6 switches, 4 buttons, 7 cameras, 12 baseline images and 8 comparison groups. No rebuild.',
      '5B: Minimal essential portable test panel and complex industrial cabinet now implemented and overview-rendered. No prior 5B implementation was found.',
      '5C: Two racks, 16 modules, 32 sockets, 24 detachable plug ends, 12 harnesses, 32 removable fasteners and 16 physical lamps; front/angle/detail verified.',
      '5D: Two wheels, axle, strut/piston, hydraulic-like body/rod, two linkages, top bracket, 10 removable fasteners, two locking pins, 5 sockets, two hoses and alignment references; three views verified.','',
      'ACTUAL LEVEL INVENTORY (14)']
    lines += [x['asset']+'\n  '+x['file'] for x in levels]
    lines += ['', 'NEW COMPONENT INVENTORIES AND PARAMETERS']
    for kind,e in r['environments'].items():
        lines.extend([kind+': '+str(e['actors'])+' actors; '+str(e['parts_by_kind']),e['inventory']])
    lines += ['','New environments: parts.present/offset/rotation; connections.source/destination and connected booleans; indicators; lighting normal/low/shadow; occlusion; distraction; ar_target; instruction; timestamp_ms; temporal_indicators; seed.',
      'Each new level has Camera_front, Camera_angle, Camera_detail. Select/pilot with e.s.view(camera_id); camera actors remain independently transformable.',
      'Seed is recorded; geometry uses no random draws. Temporal lamps use explicit timestamp_ms, 1000ms period and 50% duty, independent of rendering wall-clock time.',
      'State restoration and independent lighting were tested in Unreal. 21 fault-control configurations passed read-back rules, plus lamp timing/occlusion/distraction/AR controls. These probes are not rendered benchmark tests.',
      'Existing aviation parameters/specification: '+str(ROOT/'Saved/ARAssemblyGuard/Stage5A/inventory.json'),
      'Existing infrastructure parameters: '+str(ROOT/'Saved/ARAssemblyGuard/Stage4C/scene_state_schema.json'),'',
      'CAPABILITY MATRIX', 'V = rendered example verified; R = implemented/control-ready, task visual review pending; - = not claimed.',
      'Columns: original | expanded | infrastructure | aviation | portable | industrial | avionics | gear']
    for row in matrix['families']:lines.append(f"{row['id']:02d}. {row['family']}: "+' | '.join(row['environments'].values())+'\n    '+row['scope_and_pending_details'])
    lines += ['', 'VERIFICATION OUTPUTS',str(OUT/'validation_report.json'),str(OUT/'control_probe.json'),str(OUT/'visual_reviews.json'),str(OUT/'contact_sheet.png')]
    for x in r['screenshots']:lines.append(x['image'])
    lines += ['Existing Stage5A complete baseline contact sheet: '+str(ROOT/'Saved/ARAssemblyGuard/Stage5A/contact_sheet.png'),'', 'KNOWN LIMITATIONS']+['- '+s for s in r['limitations']]
    lines += ['', 'NEW AND MODIFIED FILES','No pre-existing protected project file changed. New source/map paths and hashes: '+str(OUT/'new_source_files.json'),
      'Complete new deliverable file paths: '+str(OUT/'files_inventory.json'),
      'Project descriptor and C++/Python audit: '+str(OUT/'project_audit.json'),
      'All new capture records, inventory, execution/validation reports and image files are beneath '+str(OUT),
      'Only the newly created landing-gear map was corrected after first rendering. No assets were downloaded, purchased or installed.','',
      'OPEN AND RERUN INSTRUCTIONS',
      'Open ARAssemblyGuard.uproject in UE5.6.1. Use Content Browser > Content > ARAssemblyGuard > Stage5B / Stage5C / Stage5D, then double-click the desired Prototype_*.umap.',
      'Do not enter Play mode. Keep the editor idle during capture. Save your own unsaved map edits first; the script refuses dirty maps.',
      'To deliberately regenerate only the four new environments: Tools > Execute Python Script, select:',str(ROOT/'Scripts/create_checkpoint_environments.py'),
      'Equivalent Output Log Cmd command: py "'+(ROOT/'Scripts/create_checkpoint_environments.py').as_posix()+'"',
      'To regenerate one new level only, use Output Log Python mode after adding the Scripts directory to sys.path:',
      "import sys; sys.path.insert(0, r'"+str(ROOT/'Scripts')+"'); import checkpoint_environments as c; c.run(['avionics'])",
      "Valid kinds: portable, industrial, avionics, gear. The gear-only entry is "+str(ROOT/'Scripts/refine_checkpoint_gear.py'),
      'To open/configure an existing new environment WITHOUT rebuilding (Output Log Python mode):',
      "import checkpoint_environments as c; e=c.open_existing('avionics'); e.s.view('Camera_front')",
      "e.apply({'parts': {'A01_F1': {'present': False}}, 'connections': {'H01': {'destination_connected': False}}, 'seed': 55301})",
      "import checkpoint_reference as ref; print(ref.classify(e.measure(), e.rules()))",
      'Restore immediately after inspection: e.reset(); e.s.save(). Never save an injected faulty state as the nominal baseline.',
      'Repeat live control probe (no renders): Tools > Execute Python Script > '+str(ROOT/'Scripts/probe_checkpoint_controls.py'),
      'Repeat offline audit from project root: python Scripts/validate_checkpoint.py (uses already installed Pillow; no installation).',
      'Any rerender changes image hashes: visually inspect the replacements and update visual_reviews.json before the audit can pass. The validator intentionally refuses stale reviews.',
      '', 'STAGE 6 READINESS',r['stage6_readiness'],
      'Future inputs can be one image, pairs, multiple viewpoints or ordered timestamped frames through checkpoint_reference.model_input. Ground truth stays in independent scene-state/rule records.',
      'Complete task-specific visual reviews for new faults, small fasteners, combined logic and temporal sequences before declaring those benchmark families validated.',
      'Stopped after environment development and checkpoint reporting. No AI evaluator, dashboard, full benchmark generation or playable walkthrough.']
    (OUT/'FINAL_CHECKPOINT_REPORT.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')

if __name__=='__main__':main()
