"""Local research playground. Uses existing provider clients; never evaluates on load."""
import hashlib,json,threading,time,uuid,sys,os
from pathlib import Path
from collections import Counter
from datetime import datetime,timezone
from typing import Literal
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse
from pydantic import BaseModel,Field,ConfigDict
from Backend.catalog import Catalog,ROOT,sha
from Backend import ai_workbench as ai
from Backend.studio_scoring import diagnose

app=FastAPI(title='ARAssemblyGuard Studio',version='1.0')
catalog=Catalog();RESULTS=ROOT/'Results';WRITE_LOCK=threading.Lock();CONFIRM_LOCK=threading.Lock();CONFIRMATIONS={}

def task(uid):
    try:return catalog.get(uid)
    except KeyError:raise HTTPException(404,'Unknown validated task')

@app.middleware('http')
async def local_writes(request:Request,call_next):
    origin=request.headers.get('origin')
    if request.method not in ['GET','HEAD','OPTIONS'] and origin and origin not in ['http://127.0.0.1:5173','http://localhost:5173','http://127.0.0.1:8000','http://localhost:8000',os.getenv('AAG_PUBLIC_ORIGIN','')]:
        from fastapi.responses import JSONResponse
        return JSONResponse({'detail':'Cross-origin mutation is not allowed.'},status_code=403)
    if request.method=='POST' and request.url.path.startswith(('/api/ai/confirmation','/api/ai/evaluate','/api/factory/generate')):
        from Backend.modes import operator_required
        try:operator_required(request)
        except HTTPException as exc:
            from fastapi.responses import JSONResponse
            return JSONResponse({'detail':exc.detail},status_code=exc.status_code)
        from Backend.modes import public_deployment
        if public_deployment() and request.url.path.startswith('/api/ai/evaluate/'):
            from fastapi.responses import JSONResponse
            return JSONResponse({'detail':'Use the model-selection endpoint with hosted spending controls.'},status_code=410)
    return await call_next(request)

@app.get('/api/health')
def health():return {'instance':os.getenv('AAG_INSTANCE'), 'pid':os.getpid(), 'status':'ok','application':'ARAssemblyGuard Studio','tasks':len(catalog.tasks),'dataset':catalog.folder.name if catalog.folder else None,'warnings':catalog.warnings}
@app.get('/api/tasks')
def tasks():return [catalog.public(t) for t in catalog.tasks.values()]
@app.get('/api/notices')
def notices():return FileResponse(ROOT/'THIRD_PARTY_NOTICES.md',media_type='text/plain; charset=utf-8')
@app.get('/api/tasks/{uid}')
def detail(uid:str):return catalog.public(task(uid))
@app.get('/api/tasks/{uid}/images/{index}')
def image(uid:str,index:int):
    t=task(uid)
    if not 0<=index<len(t['paths']):raise HTTPException(404,'Unknown image')
    return FileResponse(t['paths'][index],media_type='image/png',headers={'Cache-Control':'private, max-age=3600','X-Content-Type-Options':'nosniff'})
@app.get('/api/tasks/{uid}/reference')
def reference(uid:str):
    t=task(uid)
    return {'reference_answer':t['reference'],'original_reference':t['original_reference'],'schema_adapter':t['adapter'],
       'metadata':t['metadata'],'validation':t['validation'],'method':'Independent source scene rules; original ground truth unchanged.'}
@app.get('/api/stats')
def stats():
    rows=list(catalog.tasks.values());ar=[t['metadata']['audited_AR_specific'] for t in rows]
    return {'tasks':len(rows),'stages':dict(Counter(t['stage'] for t in rows)),
       'environments':dict(Counter(t['metadata']['environment'] or 'not recorded' for t in rows)),
       'unique_images':len({sha(p) for t in rows for p in t['paths']}), 'multi_image':sum(len(t['paths'])>1 for t in rows),'temporal':sum(bool(t['timestamps']) for t in rows),
       'audited_AR_specific':ar.count(True),'audited_non_AR_controls':ar.count(False),'legacy_AR_classification_not_audited':ar.count(None),
       'pending_extension_tasks':catalog.manifest.get('new_revision_validation',{}).get('pending_tasks',[]),
       'dataset':catalog.folder.name if catalog.folder else None,'warnings':catalog.warnings}
@app.get('/api/ai/providers')
def providers():
    rows=ai.providers()
    from Backend.modes import public_deployment
    if public_deployment() and not os.getenv('AAG_OPERATOR_TOKEN'):
        for r in rows.values():r['configured']=False
    return rows

class ConfirmRequest(BaseModel):
    model_config=ConfigDict(extra='forbid')
    task_id:str
    providers:list[Literal['openai','gemini']]=Field(min_length=1,max_length=2)
class EvaluationRequest(BaseModel):
    model_config=ConfigDict(extra='forbid')
    provider:Literal['openai','gemini']
    authorization_token:str
    authorize_request:bool=False

def evidence_fingerprint(t):
    return hashlib.sha256(json.dumps({'question':t['question'],'rules':t['rules'],'format':t['format'],'timestamps':t['timestamps'],
       'images':[sha(p) for p in t['paths']]},sort_keys=True).encode()).hexdigest()

@app.post('/api/ai/confirmation')
def confirmation(body:ConfirmRequest):
    t=task(body.task_id);configs=providers();selected=list(dict.fromkeys(body.providers))
    for p in selected:
        if not configs[p]['configured']:raise HTTPException(400,f'{p} is not configured. Set its API key and model on the backend.')
    token=uuid.uuid4().hex
    with CONFIRM_LOCK:
        for key in list(CONFIRMATIONS):
            if CONFIRMATIONS[key]['expires']<time.monotonic():del CONFIRMATIONS[key]
        CONFIRMATIONS[token]={'task':t['id'],'providers':set(selected),'expires':time.monotonic()+300,
            'fingerprint':evidence_fingerprint(t),'models':{p:configs[p]['model'] for p in selected}}
    return {'authorization_token':token,'expires_in_seconds':300,'task_id':t['id'],'image_count':len(t['paths']),
            'models':{p:configs[p]['model'] for p in selected},'notice':'Send these original images, question and fictional rules to the selected providers. API charges may apply. Exact cost is not known in advance. Ground truth and internal metadata are excluded.'}

def save_result(record):
    RESULTS.mkdir(exist_ok=True)
    with WRITE_LOCK,(RESULTS/'studio_evaluations.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(record,ensure_ascii=False)+'\n')

@app.post('/api/ai/evaluate/{uid}')
def evaluate(uid:str,body:EvaluationRequest):
    if not body.authorize_request:raise HTTPException(400,'Explicit paid API confirmation required.')
    t=task(uid);key,model=ai.get_model_config(body.provider)
    with CONFIRM_LOCK:
        consent=CONFIRMATIONS.get(body.authorization_token)
        if not consent or consent['expires']<time.monotonic() or consent['task']!=t['id'] or body.provider not in consent['providers']:
            raise HTTPException(409,'Confirmation expired, was already used, or does not match this task/provider.')
        if not key or consent['models'][body.provider]!=model or consent['fingerprint']!=evidence_fingerprint(t):raise HTTPException(409,'Model or evidence changed; confirm again.')
        consent['providers'].remove(body.provider)
    record={'run_id':uuid.uuid4().hex,'timestamp':datetime.now(timezone.utc).isoformat(),'source':'actual_model_evaluation',
      'provider':body.provider,'model':model,'task_id':t['id'],'stage':t['stage'],'family':t['family'],
      'image_count':len(t['paths']),'dataset_revision':catalog.folder.name,'evidence_sha256':consent['fingerprint'],
      'estimated_cost_usd':None,'cost_note':'Existing provider adapter does not return usage/cost; no estimate invented.'}
    started=time.perf_counter()
    # Explicit evidence allowlist. No reference, family, seed, difficulty or fault metadata reaches the provider adapter.
    evidence={k:t[k] for k in ['question','rules','format','timestamps','paths']}
    try:
        raw=(ai.predict_openai if body.provider=='openai' else ai.predict_gemini)(evidence,key,model);record['raw_prediction']=raw
        try:prediction=ai.parse_prediction(raw)
        except (ValueError,TypeError):record['status']='invalid_response'
        else:record.update(status='completed',prediction=prediction,reference=t['reference'],diagnostics=diagnose(t['reference'],prediction))
    except Exception as error:record.update(status='api_error',error_type=type(error).__name__)
    record['latency_seconds']=round(time.perf_counter()-started,3);save_result(record)
    return public_record(record)

def stored_records():
    rows=[];seen=set()
    comparisons=[]
    for ledger in (RESULTS/'comparisons').glob('*/events.jsonl'):
        try:comparisons.extend(json.loads(line)['record'] for line in ledger.read_text(encoding='utf-8').splitlines() if line.strip() and json.loads(line).get('event')=='finished')
        except (ValueError,KeyError):continue
    # Rescored/audit derivatives are intentionally excluded to avoid double counting.
    for name in ['ai_evaluations.jsonl','studio_evaluations.jsonl']:
        path=RESULTS/name
        if not path.exists():continue
        for line in path.read_text(encoding='utf-8-sig').splitlines():
            if not line.strip():continue
            try:r=json.loads(line)
            except ValueError:continue
            identity=r.get('run_id') or hashlib.sha256(line.encode()).hexdigest()
            if identity in seen:continue
            seen.add(identity);r['run_id']=identity;rows.append(r)
    for r in comparisons:
        if r.get('source')=='actual_model_evaluation' and r.get('run_id') not in seen:
            seen.add(r['run_id']);rows.append(r)
    return rows
def public_record(r):
    out={k:v for k,v in r.items() if k not in ['reference','diagnostics']}
    out['resolved_task_id']=catalog.aliases.get(r.get('task_id'),r.get('task_id'))
    if isinstance(r.get('reference'),dict) and isinstance(r.get('prediction'),dict):out['diagnostics']=diagnose(r['reference'],r['prediction'])
    return out
def summary(rows):
    complete=[r for r in rows if r.get('status')=='completed' and 'diagnostics' in r];n=len(complete)
    costs=[r['estimated_cost_usd'] for r in rows if isinstance(r.get('estimated_cost_usd'),(int,float))]
    return {'runs':len(rows),'completed':n,'unique_evaluated_tasks':len({r['resolved_task_id'] for r in complete}),
      'strict_accuracy':sum(r['diagnostics']['strict']['correct'] for r in complete)/n if n else None,
      'normalized_accuracy':sum(r['diagnostics']['normalized']['correct'] for r in complete)/n if n else None,
      'known_cost_usd':round(sum(costs),9),'runs_with_recorded_cost':len(costs),'runs_without_recorded_cost':len(rows)-len(costs),
      'scope':'Selected evaluated challenges; not overall benchmark performance.'}
@app.get('/api/history')
def history():
    rows=[public_record(r) for r in stored_records()]
    return {'records':rows,'summary':summary(rows),'per_model':{m:summary([r for r in rows if r.get('model')==m]) for m in sorted({r.get('model','unknown') for r in rows})}}

class FactoryRequest(BaseModel):
    model_config=ConfigDict(extra='forbid')
    environment:Literal['industrial','gear','aviation']='industrial'
    seed:int=Field(default=84001,ge=0,le=4294967295)
    ar:Literal['none','registered','misaligned','rotated','scaled','exploded']='registered'
    view:Literal['front','left','right','top_down','bottom_up','elevated_side','low']='front'
    optics:Literal['normal','glare','side','flashlight']='normal'
    cover:Literal['none','clear','opaque']='none'
    background:bool=True
    foreground:bool=False
@app.post('/api/factory/configuration')
def factory(body:FactoryRequest):
    scripts=str(ROOT/'Scripts')
    if scripts not in sys.path:sys.path.insert(0,scripts)
    import ar4_spec as spec
    source={'industrial':'A07','gear':'TOP_BRACKET','aviation':'G1'}[body.environment]
    v=spec.ghost(source)
    if body.ar=='misaligned':v['translation_cm']=[55,-5,0]
    if body.ar=='rotated':v['rotation']=[180,0,0]
    if body.ar=='scaled':v['scale']=[1.35]*3
    if body.ar=='exploded':v['exploded']=True
    virtual=[] if body.ar=='none' else [v]
    c=spec.sample(body.environment,body.seed,view=body.view,optics=body.optics,cover=body.cover,foreground=body.foreground,background=body.background,seed_variation=True)
    c['virtual']=virtual
    return {'schema':'ARAssemblyGuard.configuration.v1','status':'draft_not_rendered_not_validated','configuration':c,
       'workflow':'Configuration export only. Apply with ar4_scene.Environment in Unreal Editor; review new captures and independent ground truth before publication. This draft endpoint does not execute Unreal; use the configured generation panel or CLI.',
       'warning':'This draft is not captured or validated. The bounded command-line factory supports matched registration and missing-component comparisons; use its documented parameters for executable generation.'}

from Backend.modes import attach as attach_modes
attach_modes(app,catalog)
from Backend.model_evaluation import attach as attach_models
attach_models(app,sys.modules[__name__])
from Backend.gallery import attach as attach_gallery
attach_gallery(app,catalog)
from Backend.presentation import attach
attach(app,catalog,history)
