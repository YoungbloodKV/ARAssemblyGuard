import sys,importlib
from pathlib import Path
p=str(Path(__file__).resolve().parent)
if p not in sys.path:sys.path.insert(0,p)
import stage7_factory,stage7_geometry,stage7_runtime,stage7_refinement
for m in [stage7_factory,stage7_geometry,stage7_refinement,stage7_runtime]:importlib.reload(m)
stage7_runtime.run('proof')
