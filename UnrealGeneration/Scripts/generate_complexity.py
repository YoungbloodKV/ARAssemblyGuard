"""Unreal Output Log: py \".../Scripts/generate_complexity.py\" [proof|all]."""
import sys,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import complexity_registry,complexity_plan,complexity_scene,complexity_runtime
for m in [complexity_registry,complexity_plan,complexity_scene,complexity_runtime]:importlib.reload(m)
complexity_runtime.run(sys.argv[1] if len(sys.argv)>1 else 'proof')
