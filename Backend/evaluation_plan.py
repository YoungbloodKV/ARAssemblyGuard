"""40-task stratified pilot. Preview is offline; execution needs explicit request and spend caps."""
import argparse,base64,json,os,time,uuid
from datetime import datetime,timezone
from Backend.catalog import Catalog,ROOT,sha,read
from Backend import ai_workbench as ai
from Backend.studio_scoring import diagnose
FAMILIES={
 'perception_controls':['OPT_001','OPT_003','OPT_007','OPT_009','OPT_010'],
 'AR_guidance_and_positive_controls':['OPT_012','CMP_013','CMP_014','MEC_011','MEC_012'],
 'physical_faults':['CMP_005','CMP_007','CMP_009','MEC_009','pcb_faults'],
 '3D_AR_geometry':['matched_AR_geometry','world_anchored_multiview','tracking_drift','physical_move_stale_AR','exploded_reference'],
 'physical_virtual_conflicts':['ghost_missing_hardware','incorrect_virtual_depth','competing_components','partial_connector_vs_ghost','pcb_ghost'],
 'optical_uncertainty':['OPT_004','OPT_006','reflection_identity','defocus_evidence','opaque_guard'],
 'multi_view_comparison':['TMP_007','TMP_009','TMP_010','TMP_012','pcb_multiview'],
 'temporal_rules':['TMP_014','TMP_016','TMP_017','TMP_019','TMP_020']}
def build(catalog):
    byfamily={}
    for t in catalog.tasks.values():
        family=read(t['ground_truth_path']).get('task_definition',{}).get('family',t['family']);byfamily[family]=t
    rows=[]
    for category,families in FAMILIES.items():
        for family in families:
            t=byfamily[family];rows.append({'task_id':t['id'],'family':family,'stratum':category,'environment':t['metadata']['environment'],'image_count':len(t['paths']),'difficulty':t['metadata']['difficulty'],'image_sha256':[sha(p) for p in t['paths']]})
    assert len(rows)==len({r['task_id'] for r in rows})==40
    return {'schema':'aag.evaluation-plan.v1','dataset_revision':catalog.folder.name,'prompt_version':'studio-evidence-1','scoring_version':'studio-additive-1','tasks':rows,'status':'prepared_not_executed','selection':'Five tasks in each of eight capability strata. Positive controls and failures coexist; difficulty nulls remain unknown. Not a population-representative random sample.'}
def execute(catalog,manifest,args):
    if not args.authorize_paid:raise ValueError('Execution requires --authorize-paid; preview is free.')
    if not 1<=args.max_requests<=40 or args.max_cost_usd<=0 or args.input_rate is None or args.output_rate is None:raise ValueError('Positive --max-requests, --max-cost-usd, --input-rate and --output-rate are required. Rates are dollars per million tokens; verify current prices.')
    if min(args.input_rate,args.output_rate)<0:raise ValueError('Rates must be nonnegative.')
    key=os.environ.get('OPENAI_API_KEY')
    if not key:raise ValueError('OPENAI_API_KEY is not configured.')
    from openai import OpenAI
    client=OpenAI(api_key=key,timeout=90,max_retries=0);spent=0;output=ROOT/'Results';output.mkdir(exist_ok=True)
    # Budget is a stop-after-response threshold, not a provider-side hard spending cap.
    for row in manifest['tasks'][:args.max_requests]:
        if spent>=args.max_cost_usd:break
        t=catalog.get(row['task_id'])
        if [sha(p) for p in t['paths']]!=row['image_sha256']:raise ValueError('Evidence changed after planning.')
        evidence={k:t[k] for k in ['question','rules','format','timestamps','paths']};content=[{'type':'input_text','text':ai.build_prompt(evidence)}]
        for i,p in enumerate(evidence['paths']):content.extend([{'type':'input_text','text':ai.image_label(evidence,i)},{'type':'input_image','image_url':'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode(),'detail':'high'}])
        r={'run_id':uuid.uuid4().hex,'timestamp':datetime.now(timezone.utc).isoformat(),'source':'actual_model_evaluation','provider':'openai','model':args.model,'task_id':t['id'],'family':t['family'],'stage':t['stage'],'dataset_revision':manifest['dataset_revision'],'prompt_version':manifest['prompt_version'],'estimated_cost_usd':None};start=time.perf_counter()
        try:
            response=client.responses.create(model=args.model,input=[{'role':'user','content':content}],max_output_tokens=args.max_output_tokens,store=False)
            r['raw_prediction']=response.output_text or '';usage=response.usage;r['usage']=usage.model_dump() if usage else None
            if usage:
                r['estimated_cost_usd']=(usage.input_tokens*args.input_rate+usage.output_tokens*args.output_rate)/1e6;spent+=r['estimated_cost_usd'];r['cost_note']='User-supplied rates; all input tokens charged at uncached rate for conservative accounting.'
            try:prediction=ai.parse_prediction(r['raw_prediction']);r.update(status='completed',prediction=prediction,reference=t['reference'],diagnostics=diagnose(t['reference'],prediction))
            except (ValueError,TypeError):r['status']='invalid_response'
            if response.status!='completed':r['status']='incomplete_response'
        except Exception as exc:r.update(status='api_error',error_type=type(exc).__name__)
        r['latency_seconds']=round(time.perf_counter()-start,3)
        with (output/'studio_evaluations.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(r)+'\n')
        print(json.dumps({'task_id':t['id'],'status':r['status'],'recorded_spend_usd':spent}),flush=True)
        if r['estimated_cost_usd'] is None:print('Stopped: missing usage/cost; no further requests.');break

def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['preview','execute']);p.add_argument('--model',default=os.getenv('OPENAI_MODEL','gpt-5.4-mini'));p.add_argument('--authorize-paid',action='store_true');p.add_argument('--max-requests',type=int,default=0);p.add_argument('--max-cost-usd',type=float,default=0);p.add_argument('--input-rate',type=float);p.add_argument('--output-rate',type=float);p.add_argument('--max-output-tokens',type=int,default=2000);args=p.parse_args()
    if not 128<=args.max_output_tokens<=4000:raise ValueError('Output token cap must be 128–4000')
    c=Catalog();m=build(c)
    if args.action=='preview':
        out=ROOT/'Evaluation';out.mkdir(exist_ok=True);(out/'balanced_40.json').write_text(json.dumps(m,indent=2));print(json.dumps({'tasks':len(m['tasks']),'strata':{k:len(v) for k,v in FAMILIES.items()},'live_requests':0,'execution_provider':'OpenAI','model':args.model,'cost_limit_policy':'Stops after usage-reported cost reaches cap; may exceed by one request. Provider-side budget recommended. No default rates are assumed.'},indent=2))
    else:execute(c,m,args)
if __name__=='__main__':main()
