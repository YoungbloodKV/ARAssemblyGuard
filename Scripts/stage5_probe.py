import unreal,json
from pathlib import Path
e=unreal.EditorAssetLibrary;m=unreal.MaterialEditingLibrary
base=unreal.load_asset('/Game/ARAssemblyGuard/Stage5A/Materials/M_Surface')
mi=unreal.load_asset('/Game/ARAssemblyGuard/Stage5A/Materials/MI_Panel')
d={'methods':[x for x in dir(m) if 'parameter' in x], 'base':str(base),'instance':str(mi)}
for name in ['get_vector_parameter_names','get_scalar_parameter_names']:
 try:d[name]=[str(x) for x in getattr(m,name)(base)]
 except Exception as ex:d[name]=str(ex)
if mi:
 d['parent']=str(mi.get_editor_property('parent'))
 d['set_tint_result']=m.set_material_instance_vector_parameter_value(mi,'Tint',unreal.LinearColor(.045,.065,.075,1))
 d['tint_readback']=str(m.get_material_instance_vector_parameter_value(mi,'Tint'))
 d['vector_overrides']=str(mi.get_editor_property('vector_parameter_values'))
Path(unreal.Paths.project_dir(),'Saved/ARAssemblyGuard/Stage5A/probe.json').write_text(json.dumps(d,indent=2))
import stage5_aviation as a
a.u.write(a.OUT/'state_probe.json',a.measured_state(unreal._aag5_scene))
unreal._aag5_scene.view('Camera_Overview')
