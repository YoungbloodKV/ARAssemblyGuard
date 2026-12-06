import sys,importlib
from pathlib import Path
p=str(Path(__file__).resolve().parent)
if p not in sys.path:sys.path.insert(0,p)
import stage6cd_plan,stage6cd_runtime
importlib.reload(stage6cd_plan);importlib.reload(stage6cd_runtime)
stage6cd_runtime.run('C')
