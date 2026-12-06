"""Shared mode detection and bounded, configured generation. No fake renders."""
import hashlib,hmac,json,os,random,subprocess,sys,threading,time,uuid
from pathlib import Path
from threading import Thread as WorkerThread
from fastapi import HTTPException,Request,Query
from pydantic import BaseModel,ConfigDict,Field
from typing import Literal
from Backend.catalog import ROOT,read
JOBS={};LOCK=threading.Lock()
def public_deployment():return os.getenv('AAG_DEPLOYMENT','local')=='public'
def operator_required(request):
    if not public_deployment():return
    token=os.getenv('AAG_OPERATOR_TOKEN','');provided=request.headers.get('authorization','')
    if not token or not hmac.compare_digest(provided,'Bearer '+token):raise HTTPException(403,'Operator authorization is required for paid inference or live generation on this hosted application.')
def capability():
    enabled=os.getenv('AAG_ENABLE_GENERATION')=='1';engine=Path(os.getenv('UE_ROOT',''))/'Engine/Binaries/Win64/UnrealEditor.exe'
    try:
        v=read(Path(os.getenv('UE_ROOT',''))/'Engine/Build/Build.version');version=[v.get(k) for k in ['MajorVersion','MinorVersion','PatchVersion']]
    except (OSError,ValueError):version=None
    sources=['Stage6B/industrial_Working.umap','Stage6C/gear_Working.umap','Stage6D/aviation_Working.umap']
    supported=enabled and os.name=='nt' and version==[5,6,1] and engine.is_file() and all((ROOT/'Content/ARAssemblyGuard'/p).is_file() for p in sources)
    if public_deployment() and not os.getenv('AAG_OPERATOR_TOKEN'):supported=False
    return {'dataset_mode':True,'live_generation_available':supported,'deployment':os.getenv('AAG_DEPLOYMENT','local'),'operator_required':public_deployment(),
      'reason':'Configured Windows Unreal worker is available.' if supported else 'Live Unreal generation is unavailable on this backend. The validated dataset, demonstration, history and validation remain fully functional.',
      'generation_policy':'New Unreal captures only; no image retrieval is presented as rendering. Publication requires a separate visual review.',
      'supported_environments':['industrial','gear','aviation'],'max_tasks_per_job':4,'cli':'GENERATE.bat run --environment industrial --count 1 --seed 20261205 --ar misaligned'}
class Generation(BaseModel):
    model_config=ConfigDict(extra='forbid')
    environment:Literal['industrial','gear','aviation']='industrial';count:int=Field(default=1,ge=1,le=4);seed:int=Field(default=20261205,ge=0,le=4294967295)
    fault:Literal['none','missing']='none';ar:Literal['mixed','misaligned','rotated','scaled']='misaligned'
    view:Literal['front','left','right','top_down','bottom_up','elevated_side','low']='front';lighting:Literal['normal','glare','side','flashlight']='normal'
    occlusion:Literal['none','clear','opaque']='none';sequence:Literal['none','left_centre_right','drift']='none';background:bool=True;foreground:bool=False

def attach(app,catalog):
    @app.get('/api/modes')
    def modes():return capability()
    @app.get('/api/retrieve')
    def retrieve(seed:int=Query(ge=0,le=4294967295),environment:str='',query:str='',evidence:Literal['','ar','control','multi','temporal']=''):
        pool=[t for t in catalog.tasks.values() if (not environment or t['metadata']['environment']==environment) and (not query or query.lower() in (t['id']+' '+t['question']+' '+str(t['metadata']['environment'])).lower())]
        if evidence:pool=[t for t in pool if (t['metadata']['audited_AR_specific'] is True if evidence=='ar' else t['metadata']['audited_AR_specific'] is False if evidence=='control' else len(t['paths'])>1 if evidence=='multi' else bool(t['timestamps']))]
        pool.sort(key=lambda t:t['id'])
        if not pool:raise HTTPException(404,'No validated challenge matches these filters.')
        fingerprint=hashlib.sha256(json.dumps([t['id'] for t in pool]).encode()).hexdigest()
        return {'task':catalog.public(random.Random(seed).choice(pool)),'seed':seed,'pool_sha256':fingerprint,'pool_size':len(pool),'operation':'seeded_retrieval_existing_validated_evidence_not_generation'}
    @app.post('/api/factory/plan')
    def planning(body:Generation):
        sys.path.insert(0,str(ROOT/'Scripts')) if str(ROOT/'Scripts') not in sys.path else None
        import task_factory
        try:p=task_factory.plan(body.model_dump())
        except ValueError as exc:raise HTTPException(422,str(exc))
        return {'run_id':p['run_id'],'configuration':p['configuration'],'configuration_sha256':p['configuration_sha256'],'task_count':len(p['tasks']),'planned_captures':p['planned_captures'],'status':'plan_only_no_render'}
    @app.post('/api/factory/generate')
    def generate(body:Generation,request:Request):
        operator_required(request)
        if not capability()['live_generation_available']:raise HTTPException(503,capability()['reason'])
        planning(body)
        with LOCK:
            if any(j['status']=='running' for j in JOBS.values()):raise HTTPException(409,'One generation job is already running.')
            import task_factory
            path=task_factory.prepare(body.model_dump());uid=uuid.uuid4().hex;job={'id':uid,'run_id':read(path)['run_id'],'status':'running','configuration':body.model_dump(),'message':'Starting the actual Unreal worker. Existing editor sessions must be saved and closed.'};JOBS[uid]=job
        def worker():
            log=path.parent/'runtime/application_job.log'
            try:
                with log.open('w',encoding='utf-8') as stream:
                    result=subprocess.run([sys.executable,str(ROOT/'Scripts/task_factory.py'),'run','--request',str(path),'--ue-root',os.environ['UE_ROOT']],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=950,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
                job['status']='awaiting_visual_review' if result.returncode==0 else 'failed'
                job['message']='Actual candidate is ready. Review its full-resolution evidence and use the documented publish command; it is not yet part of the validated library.' if result.returncode==0 else 'Generation did not finish. Check the run checkpoint and application_job.log; no task was promoted.'
            except Exception as exc:job.update(status='failed',message='Worker stopped: '+type(exc).__name__+'. Check its checkpoint; no task was promoted.')
        WorkerThread(target=worker,daemon=True).start();return dict(job)
    @app.get('/api/factory/jobs/{uid}')
    def job(uid:str):
        if uid not in JOBS:raise HTTPException(404,'Unknown job; inspect the saved checkpoint after server restart.')
        return dict(JOBS[uid])
