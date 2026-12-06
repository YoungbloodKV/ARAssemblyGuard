"""UE Cmd: py \".../Scripts/generate_ar4.py\" [proof|all]. Never auto-validates."""
import sys,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ar4_spec,ar4_pcb,ar4_plan,ar4_scene,ar4_runtime
for m in [ar4_spec,ar4_pcb,ar4_plan,ar4_scene,ar4_runtime]:importlib.reload(m)
ar4_runtime.run(sys.argv[1] if len(sys.argv)>1 else 'proof')
