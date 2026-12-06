"""Execute in Unreal Output Log: py <absolute path to this file>."""
import sys,importlib
from pathlib import Path
import unreal
sys.path.insert(0,str(Path(unreal.Paths.project_dir())/'Scripts'))
import stage5_aviation
# Restore with the previous module definitions before reloading an edited schema.
previous=getattr(unreal,'_aag5_capture',None)
if previous:
    if previous.running:raise RuntimeError('Stage5A capture is still running')
    if previous.scene:
        previous.restore();previous.scene.save();previous.scene.items={}
    previous.scene=None;previous.task=None
    unreal._aag5_capture=None
importlib.reload(stage5_aviation)
stage5_aviation.run()
