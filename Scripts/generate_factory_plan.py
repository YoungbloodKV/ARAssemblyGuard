"""UE: py \".../generate_factory_plan.py\" \".../plan.json\".
Rerunning the same plan resumes valid checkpoints; nothing is auto-validated.
"""
import sys,json,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage7_factory as factory,stage7_geometry,stage7_refinement,stage7_runtime as runtime
for m in [factory,stage7_geometry,stage7_refinement,runtime]:importlib.reload(m)
path=Path(sys.argv[1]) if len(sys.argv)>1 else runtime.OUT/'factory_smoke_plan.json'
plan=json.loads(path.read_text());keys=[]
for job in plan['jobs']:
    c=factory.sample(**job['request']);assert c==job['configuration'] and factory.digest(c)==job['configuration_sha256']
    key='request_'+factory.digest(c)[:20];keys.append(key)
    factory.FRAMES[key]={'family':key,'environment':c['environment'],'phase':'batch','camera':c['camera'],'config':c,'seed':c['seed'],'reuse':None,'revision':factory.OUTPUT_REVISION}
runtime.run('batch',only=keys)
