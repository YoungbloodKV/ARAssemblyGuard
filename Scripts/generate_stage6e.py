"""Run in UE Output Log: py \"<project>/Scripts/generate_stage6e.py\"."""
import sys,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage7_factory,stage7_geometry,stage7_runtime,stage7_refinement
for module in [stage7_factory,stage7_geometry,stage7_refinement,stage7_runtime]:importlib.reload(module)
stage7_runtime.run('batch')
