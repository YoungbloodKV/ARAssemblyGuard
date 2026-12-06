"""Read the installed spline Python API without changing the editor scene."""
import unreal, json
from pathlib import Path
out=Path(unreal.Paths.project_dir()).resolve()/'Saved/ARAssemblyGuard/Stage7/Revision_01'
out.mkdir(parents=True,exist_ok=True)
data={}
for name in ['SplineMeshActor','SplineMeshComponent','SplineMeshAxis','MaterialExpressionConstant']:
    obj=getattr(unreal,name,None);data[name]={'available':obj is not None,'doc':getattr(obj,'__doc__','')}
for name in ['set_start_and_end','set_forward_axis','set_start_scale','set_end_scale','set_spline_up_dir','get_start_position','get_start_tangent','get_end_position','get_end_tangent']:
    data[name]=getattr(getattr(unreal.SplineMeshComponent,name,None),'__doc__','MISSING')
(out/'installed_api_probe.json').write_text(json.dumps(data,indent=2))
unreal.log('Stage7 installed spline API probe complete; scene unchanged.')
