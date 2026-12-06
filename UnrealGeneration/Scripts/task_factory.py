"""Bounded Mode B entry point. Planning never claims to render or validate."""
import argparse,copy,hashlib,json,os,random,shutil,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'Scripts'))
import ar4_spec as spec,ar4_reference as reference
from stage7_factory import digest
VERSION='factory-1.0'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,v):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def plan(configuration):
    c=copy.deepcopy(configuration);kind=c['environment'];count=c['count'];seed=c['seed']
    if kind not in ['industrial','gear','aviation'] or not 1<=count<=4 or not 0<=seed<=4294967295:raise ValueError('Unsupported environment/count/seed')
    if c['fault']=='missing' and kind=='aviation':raise ValueError('Missing geometry is supported for industrial A07 and mechanical TOP_BRACKET only.')
    if c['fault']=='missing' and c['sequence']!='none':raise ValueError('Missing-component comparison uses a fixed camera.')
    run='gen_'+digest({'version':VERSION,'configuration':c})[:16];frames={};tasks=[];target={'industrial':'A07','gear':'TOP_BRACKET','aviation':'G1'}[kind]
    for n in range(count):
        taskseed=(seed+n)%4294967296;rng=random.Random(taskseed);members=[]
        modes=['none','registered',c['ar']]
        if c['fault']=='missing':modes=['none','registered']
        if c['sequence']!='none':modes=['registered']*3
        for j,mode in enumerate(modes):
            v=spec.ghost(target)
            if mode=='mixed':mode=rng.choice(['misaligned','rotated','scaled'])
            if mode=='misaligned':v['translation_cm']=[rng.choice([-1,1])*rng.uniform(35,60),-5,rng.uniform(-8,8)]
            if mode=='rotated':v['rotation']=[rng.choice([90,180]),0,0]
            if mode=='scaled':v['scale']=[rng.choice([.7,1.35])]*3
            view=c['view']
            if c['sequence']=='left_centre_right':view=['left','front','right'][j]
            if c['sequence']=='drift':
                view=['front','left','right'][j];v['camera_drift_per_cm']=.22
            camera=None
            if view=='front' and kind=='industrial':camera={'position':[80,-500,305],'target':[0,-15,250],'fov':56}
            cfg=spec.sample(kind,taskseed,view=view,camera=camera,optics=c['lighting'],cover=c['occlusion'],background=c['background'],foreground=c['foreground'],seed_variation=True)
            cfg['revision']=run;cfg['virtual']=[] if mode=='none' else [v]
            if c['fault']=='missing':cfg['base']['equipment']={'parts':{target:{'present':False}}}
            name=f'case_{n+1}_view_{j+1}';f={'name':name,'key':'x_'+digest({'run':run,'name':name,'configuration':cfg})[:20],'configuration':cfg,'phase':'proof'};frames[name]=f;members.append(name)
        missing=c['fault']=='missing';task={'task_id':'g_'+digest({'run':run,'case':n})[:20],'family':run+'_case_'+str(n+1),'frames':members,
          'question':f'Is {target} physically installed in each image, and which images contain a virtual copy?' if missing else f'For each image, identify whether a 3D AR reference is present for {target}. For each virtual component, classify its registration as correct or incorrect and list position, orientation or scale errors.',
          'rule':'physical_presence' if missing else 'virtual_fit','scope':{'components':[target]} if missing else {},
          'fictional_rules':'Cyan translucent mesh geometry is virtual, never proof of physical installation. A registered reference matches its physical anchor within 5 cm, orientation within 5 degrees and scale within 5%. A 5 cm front-surface offset is permitted.',
          'reasoning_category':'AR_physical_virtual_identity' if missing else 'AR_geometry','group':run+'_'+str(n),'validation_status':'pending','seed':taskseed}
        if c['sequence']!='none':task['timestamps_ms']=[0,1000,2000]
        tasks.append(task)
    return {'schema':'aag.factory.plan.v1','version':VERSION,'run_id':run,'configuration':c,'configuration_sha256':digest(c),'frames':frames,'tasks':tasks,'planned_captures':len(frames),'render_ceiling':len(frames)+2,'automatic_publication':False}

def prepare(c):
    p=plan(c);out=ROOT/'Dataset/Generated'/p['run_id'];path=out/'request.json'
    if path.exists():
        if read(path)!=p:raise ValueError('Immutable plan mismatch. Use a new configuration.')
        return path
    write(path,p)
    protected=read(ROOT/'Saved/ARAssemblyGuard/Stage7/Complexity_Revision_04/protected_checkpoint.json') if (ROOT/'Saved/ARAssemblyGuard/Stage7/Complexity_Revision_04/protected_checkpoint.json').exists() else {}
    for base in [ROOT/'Dataset/Unified/Stage7_AR_Revision_04',ROOT/'Content/ARAssemblyGuard/Stage7/Complexity_Revision_04',ROOT/'Dataset/Imports',ROOT/'Results']:
        for file in base.rglob('*'):
            if file.is_file():protected[file.relative_to(ROOT).as_posix()]=sha(file)
    if (ROOT/'Dataset/imports.json').exists():protected['Dataset/imports.json']=sha(ROOT/'Dataset/imports.json')
    write(out/'runtime/protected_checkpoint.json',protected);return path

def launch(path,ue_root):
    p=read(path);require_plan(p);exe=Path(ue_root)/'Engine/Binaries/Win64/UnrealEditor.exe'
    if not exe.is_file():raise ValueError('UE_ROOT must contain Engine/Binaries/Win64/UnrealEditor.exe (Unreal 5.6.1).')
    if os.name=='nt':
        check=subprocess.run(['powershell','-NoProfile','-Command',"[bool](Get-Process UnrealEditor -ErrorAction SilentlyContinue)"],capture_output=True,text=True)
        if check.stdout.strip()=='True':raise ValueError('An editor is already open. Save work and run factory_unreal.py from its Python console with the absolute request path; do not launch a second editor.')
    env=os.environ.copy();env['AAG_FACTORY_PLAN']=str(Path(path).resolve());script=(ROOT/'Scripts/factory_unreal.py').as_posix()
    command=[str(exe),str(ROOT/'ARAssemblyGuard.uproject'),'-ForceEnablePython','-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities','-NoSplash',"-ExecCmds=py import runpy;runpy.run_path('"+script+"')"]
    proc=subprocess.Popen(command,cwd=ROOT,env=env);out=Path(path).parent
    write(out/'runtime/launch.json',{'pid':proc.pid,'engine':str(exe),'configuration_sha256':p['configuration_sha256'],'method':'Full editor, deferred Slate startup and asynchronous screenshots; no persistent project-setting edits.'})
    print('Launched editor PID',proc.pid,'for',p['run_id'],flush=True)
    deadline=time.monotonic()+900;last=None;launched_at=time.time();state={}
    while time.monotonic()<deadline:
        status=out/'runtime/execution.json'
        if status.exists():
            state=read(status);message=(state.get('status'),state.get('frame'),state.get('completed'))
            if message!=last:print(json.dumps(state),flush=True);last=message
            if state['status']=='failed':raise RuntimeError('Unreal execution failed; preserved checkpoint: '+str(status))
        if (out/'candidate/manifest.json').exists() and state.get('status')=='captures_complete_pending_visual_review' and status.stat().st_mtime>=launched_at:print('Actual captures and candidate exported. Visual review required:',out/'candidate',flush=True);return
        if proc.poll() is not None:raise RuntimeError('Editor exited before export. See Saved/Logs and the runtime checkpoint.')
        time.sleep(2)
    raise RuntimeError('Bounded wait expired. Editor was not terminated. Check runtime/execution.json, then resume the same request.')

def require_plan(p):
    if p!=plan(p['configuration']):raise ValueError('Plan or configuration fingerprint mismatch')

def export_candidate(path):
    from Backend.validation import png_decode
    p=read(path);require_plan(p);folder=Path(path).parent;out=folder/'candidate';inputs=[];inventory=[];images={}
    for t in p['tasks']:
        records=[];names=[]
        for name in t['frames']:
            f=p['frames'][name];r=read(folder/'runtime/records'/(f['key']+'.json'));image=folder/'images'/('im_'+f['key'][2:]+'.png')
            if r['definition_sha256']!=digest(f) or not r['state_restored'] or sha(image)!=r['png']['sha256']:raise ValueError('Capture hash/definition/reset mismatch')
            png_decode(image);dest='images/im_'+sha(image)[:24]+'.png';(out/'images').mkdir(parents=True,exist_ok=True)
            if not (out/dest).exists():shutil.copy2(image,out/dest)
            images[dest]=sha(image);records.append(r);names.append(dest)
        result=reference.calculate(t,records);gt={**result,'task_id':t['task_id'],'ordered_images':names,'image_sha256':[images[x] for x in names],'task_definition':t,'capture_records':records,'source_stage':'GEN','source_id':t['task_id'],'validation':{'status':'pending_visual_review'}}
        file='ground_truth/'+t['task_id']+'.json';write(out/file,gt)
        fmt={'type':'JSON object','fields':{'physical_installation_by_image':'Ordered list of objects mapping requested component identifiers to booleans','virtual_components_by_image':'Ordered lists of virtual component identifiers'}} if t['rule']=='physical_presence' else {'type':'JSON object','fields':{'views':'Ordered objects: AR_present (boolean), components (list of objects with component identifier, classification correct/incorrect and errors list containing position/orientation/scale as applicable). Use an empty components list if no AR exists.'}}
        item={k:t[k] for k in ['task_id','question','fictional_rules']};item.update(images=names,required_response_format=fmt)
        if t.get('timestamps_ms'):item['timestamps_ms']=t['timestamps_ms']
        inputs.append(item);inventory.append({'task_id':t['task_id'],'source_stage':'GEN','source_id':t['task_id'],'images':names,'ground_truth':file,'environment':p['configuration']['environment'],'reasoning_category':t['reasoning_category'],'seed':t['seed'],'difficulty':None,'answerability':'pending_visual_review'})
    write(out/'model_inputs.json',inputs);manifest={'schema':'aag.generated.v1','status':'candidate_not_validated','validated_tasks':len(inputs),'inventory':inventory,'images':images,'model_inputs_sha256':sha(out/'model_inputs.json'),'configuration_sha256':p['configuration_sha256']};write(out/'manifest.json',manifest)
    template={'run_id':p['run_id'],'configuration_sha256':p['configuration_sha256'],'reviewer':'','tasks':{t['task_id']:{'status':'pending','image_sha256':[images[x] for x in row['images']],'reference_sha256':digest(read(out/row['ground_truth'])['reference_answer']),'notes':''} for t,row in zip(p['tasks'],inventory)}}
    if not (folder/'visual_review.json').exists():write(folder/'visual_review.json',template)
    return out

def publish(path):
    from Backend.validation import validate_record,png_decode
    p=read(path);folder=Path(path).parent;candidate=folder/'candidate';review=read(folder/'visual_review.json');m=read(candidate/'manifest.json');inputs=read(candidate/'model_inputs.json')
    require_plan(p)
    if review['configuration_sha256']!=p['configuration_sha256'] or not review.get('reviewer'):raise ValueError('Named, hash-bound visual review required')
    for row,i in zip(m['inventory'],inputs):
        gt=read(candidate/row['ground_truth']);r=review['tasks'][row['task_id']]
        if r['status']!='pass' or not r['notes'].strip() or r['image_sha256']!=gt['image_sha256'] or r['reference_sha256']!=digest(gt['reference_answer']):raise ValueError('Every task requires current image- and answer-bound visual review')
        if reference.calculate(gt['task_definition'],gt['capture_records'])['reference_answer']!=gt['reference_answer']:raise ValueError('Independent reference mismatch')
        validate_record(candidate,i,row,gt,m['images'])
    for file,h in m['images'].items():
        if sha(candidate/file)!=h:raise ValueError('Evidence hash mismatch')
        png_decode(candidate/file)
    out=ROOT/'Dataset/Imports'/p['run_id']
    if out.exists():raise ValueError('Published import is immutable; already exists')
    shutil.copytree(candidate,out);m['status']='validated_import';m['visual_review']=review
    for row in m['inventory']:
        gt=read(out/row['ground_truth']);gt['validation']={'status':'validated','visual_review':review['tasks'][row['task_id']]};write(out/row['ground_truth'],gt);row['answerability']='reviewed'
    m['ground_truth_hashes']={r['ground_truth']:sha(out/r['ground_truth']) for r in m['inventory']};write(out/'manifest.json',m)
    registry=ROOT/'Dataset/imports.json';entries=read(registry) if registry.exists() else []
    entries.append({'folder':out.relative_to(ROOT).as_posix(),'manifest_sha256':sha(out/'manifest.json')});write(registry,entries);print('Validated import published:',out,'Restart Studio to discover it.')

def parser():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['plan','run','resume','export','publish']);p.add_argument('--request',type=Path)
    p.add_argument('--environment',choices=['industrial','gear','aviation'],default='industrial');p.add_argument('--count',type=int,choices=range(1,5),default=1);p.add_argument('--seed',type=int,default=20261204)
    p.add_argument('--fault',choices=['none','missing'],default='none');p.add_argument('--ar',choices=['mixed','misaligned','rotated','scaled'],default='mixed')
    p.add_argument('--view',choices=['front','left','right','top_down','bottom_up','elevated_side','low'],default='front');p.add_argument('--lighting',choices=['normal','glare','side','flashlight'],default='normal');p.add_argument('--occlusion',choices=['none','clear','opaque'],default='none');p.add_argument('--sequence',choices=['none','left_centre_right','drift'],default='none');p.add_argument('--no-background',action='store_true');p.add_argument('--foreground',action='store_true');p.add_argument('--ue-root',default=os.getenv('UE_ROOT','YOUR_UNREAL_ENGINE_ROOT'));return p
if __name__=='__main__':
    a=parser().parse_args();c={k:getattr(a,k) for k in ['environment','count','seed','fault','ar','view','lighting','occlusion','sequence','foreground']};c['background']=not a.no_background
    try:
        path=a.request or prepare(c);require_plan(read(path));print(str(path.resolve()),flush=True)
        if a.action in ['run','resume']:launch(path,a.ue_root)
        elif a.action=='export':print(export_candidate(path))
        elif a.action=='publish':publish(path)
    except Exception as exc:print(type(exc).__name__+': '+str(exc),file=sys.stderr);sys.exit(1)
