"""Persistent cumulative gate for hosted judge requests. No automatic paid retry."""
import os,time
from fastapi import HTTPException
from Backend.modes import public_deployment

def evaluate_and_store(studio,task,row,run):
    def perform():
        record=run(task,row);record['dataset_revision']=studio.catalog.folder.name
        studio.save_result(record);return record
    if not public_deployment():return perform()
    from Backend.comparative_evaluation import exclusive,events,append
    from Backend.model_evaluation import estimate
    try:
        cap=int(os.getenv('AAG_LIVE_MAX_REQUESTS','0'));budget=float(os.getenv('AAG_LIVE_MAX_COST_USD','0'))
        if not 0<cap<=500 or not 0<budget<=100:raise ValueError()
    except ValueError:raise HTTPException(403,'Hosted inference budget is not enabled by the operator.')
    folder=studio.RESULTS/'hosted_budget';folder.mkdir(parents=True,exist_ok=True)
    try:
        with exclusive(folder/'execution.lock'):
            ledger=folder/'events.jsonl';log=events(ledger)
            starts={e['request_id'] for e in log if e['event']=='started'}
            finished={e['request_id']:e['record'] for e in log if e['event']=='finished'}
            if starts-finished.keys() or any(r.get('estimated_cost_usd') is None for r in finished.values()):
                raise HTTPException(409,'Prior request outcome or cost is unknown. Operator reconciliation is required; no automatic retry.')
            spent=sum(r['estimated_cost_usd'] for r in finished.values())
            if sum(e.get('event')=='started' and time.time()-e.get('started_at_epoch',0)<60 for e in log)>=6:
                raise HTTPException(429,'Judge inference is limited to six requests per minute. Wait before explicitly retrying.')
            if len(starts)>=cap or spent+estimate(row['id'],len(task['paths']))>budget:
                raise HTTPException(403,'Hosted cumulative request or spending threshold reached.')
            import uuid
            uid=uuid.uuid4().hex
            append(ledger,{'event':'started','request_id':uid,'task_id':task['id'],'model_id':row['id'],'started_at_epoch':time.time()})
            record=perform()
            append(ledger,{'event':'finished','request_id':uid,'record':record})
            return record
    except (BlockingIOError,OSError):raise HTTPException(409,'Hosted ledger is busy or unavailable. Inspect its request status before retrying.')
