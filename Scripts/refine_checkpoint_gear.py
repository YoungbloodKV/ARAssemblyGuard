"""Essential gear-only geometry fix and three replacement verification views."""
import sys,importlib
from pathlib import Path
import unreal
sys.path.insert(0,str(Path(unreal.Paths.project_dir())/'Scripts'))
import checkpoint_environments as c
importlib.reload(c)
c.run(['gear'])
