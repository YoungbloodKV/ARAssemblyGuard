"""Offline guided evidence and production frontend; no model calls."""
import os,threading,time
from pathlib import Path
from fastapi import HTTPException
from fastapi.responses import FileResponse
from Backend.catalog import ROOT,read
VALIDATION_LOCK=threading.Lock()
LAST_VALIDATION=0.

def demo_steps(catalog,history):
    definitions=[('matched_AR_geometry','Same hardware, three AR interpretations','Compare no AR, registered geometry and deliberately incorrect geometry. Physical states are matched.','AR4'),
      ('OPT_012','A genuine model success','Replay the saved response: the model correctly detects the AR contradiction.','6A'),
      ('CMP_013','Misleading guidance','Compare the saved target identification with the independent reference. This is a selected failure, not a benchmark-wide result.','6B'),
      ('ghost_missing_hardware','Virtual is not installed','Inspect the same missing physical module with and without a transparent virtual replacement. No model prediction has been recorded for this example.','AR4'),
      ('virtual_assembly','Mechanical virtual assembly','Distinguish the physical fixture from the multi-component virtual reference.','AR4'),
      ('pcb_faults','Small physical faults','Use two original views to inspect IC orientation, a pin, a capacitor and a bridge. This is procedural fictional PCB geometry.','AR4'),
      ('pcb_multiview','Combine viewpoints','Check population across two viewpoints. The camera changes; physical population does not.','AR4'),
      ('TMP_020','Follow the sequence','Replay the genuine four-frame result: three classifications match, with extra reported transitions.','6D'),
      ('OPT_006','Correct values, wrong wrapper','The saved response matches after controlled format normalization, while strict scoring remains a failure.','6A')]
    steps=[]
    for family,title,explanation,stage in definitions:
        matches=[t for t in catalog.tasks.values() if t['stage']==stage and (t['family']==family or read(t['ground_truth_path']).get('task_definition',{}).get('family')==family)]
        if not matches:continue
        t=matches[0];records=[r for r in history['records'] if r['resolved_task_id']==t['id']]
        steps.append({'task_id':t['id'],'title':title,'explanation':explanation,'saved_evaluations':records,'response_label':'Saved evaluation — no live inference' if records else 'No recorded prediction for this example'})
    # Keep nine steps. Only substitute the matched factory demonstration after a
    # genuine successful API response has actually been recorded for that proof.
    proofs=[t for t in catalog.tasks.values() if t['stage']=='GEN' and len(t['paths'])==3]
    for proof in proofs:
        records=[r for r in history['records'] if r['resolved_task_id']==proof['id'] and r.get('source')=='actual_model_evaluation' and r.get('status')=='completed']
        if records:
            steps[0]={'task_id':proof['id'],'title':'Genuine factory proof: three AR interpretations','explanation':'New Unreal factory captures with matched physical state, saved model predictions and independent reference verification. This demonstration is separate from the balanced 40-task comparison.','saved_evaluations':records,'response_label':'Saved evaluation — no live inference'}
            break
    return {'schema':'aag.demo.v1','offline':True,'steps':steps}

def attach(app,catalog,history):
    @app.get('/api/demo')
    def demo():return demo_steps(catalog,history())
    @app.post('/api/validate')
    def validate():
        global LAST_VALIDATION
        from Backend.modes import public_deployment
        if public_deployment() and time.monotonic()-LAST_VALIDATION<60:raise HTTPException(429,'Please wait one minute between hosted validation runs. The latest real report remains available.')
        if not VALIDATION_LOCK.acquire(blocking=False):raise HTTPException(409,'Validation is already running.')
        try:
            from Backend.validation import run_all
            result=run_all();LAST_VALIDATION=time.monotonic();return result
        finally:VALIDATION_LOCK.release()
    @app.get('/api/validation/latest')
    def latest():
        path=ROOT/'Reports/validation_latest.json'
        if not path.is_file():raise HTTPException(404,'No saved validation run. Use Validate benchmark.')
        return read(path)
    @app.get('/{asset:path}',include_in_schema=False)
    def frontend(asset:str):
        if asset.startswith(('api/','docs/','openapi')):raise HTTPException(404,'Unknown endpoint')
        dist=ROOT/'Frontend/studio/dist';p=(dist/asset).resolve()
        if not p.is_relative_to(dist.resolve()):raise HTTPException(404)
        if p.is_file():return FileResponse(p)
        if asset and '.' in Path(asset).name:raise HTTPException(404,'Missing static asset')
        if not (dist/'index.html').exists():raise HTTPException(503,'Production frontend missing. Build Frontend/studio or use the prebuilt submission.')
        return FileResponse(dist/'index.html')
