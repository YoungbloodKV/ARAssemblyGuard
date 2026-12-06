"""UE console: py \".../generate_factory_request.py\" \".../request.json\".
Arbitrary new captures remain unvalidated until explicit visual review.
"""
import sys,importlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage7_factory as factory,stage7_geometry,stage7_refinement,stage7_runtime as runtime
for m in [factory,stage7_geometry,stage7_refinement,runtime]:importlib.reload(m)
path=Path(sys.argv[1]) if len(sys.argv)>1 else runtime.OUT/'request.json'
request=json.loads(path.read_text());c=factory.sample(**request['request'])
assert factory.digest(c)==request['configuration_sha256'] and c==request['configuration']
key='request_'+factory.digest(c)[:20]
factory.FRAMES[key]={'family':key,'environment':c['environment'],'phase':'batch','camera':c['camera'],'config':c,'seed':c['seed'],'reuse':None,'revision':factory.OUTPUT_REVISION}
runtime.run('batch',only=[key])
