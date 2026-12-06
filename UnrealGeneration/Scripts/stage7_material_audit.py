"""Read-only audit of the material saved at the preceding editor shutdown."""
import unreal,json,hashlib
from pathlib import Path
root=Path(unreal.Paths.project_dir()).resolve();out=root/'Saved/ARAssemblyGuard/Stage7/Revision_01'
m=unreal.load_asset('/Game/ARAssemblyGuard/Stage5A/Materials/M_Surface');mel=unreal.MaterialEditingLibrary
data={'asset':m.get_path_name(),'inspection':'read_only','properties':{}}
for k in ['used_with_spline_meshes','blend_mode','shading_model','two_sided','automatically_set_usage_in_editor']:
    try:data['properties'][k]=str(m.get_editor_property(k))
    except Exception as e:data['properties'][k]=str(e)
data['scalar_defaults']={str(n):mel.get_material_default_scalar_parameter_value(m,n) for n in mel.get_scalar_parameter_names(m)}
data['vector_defaults']={str(n):str(mel.get_material_default_vector_parameter_value(m,n)) for n in mel.get_vector_parameter_names(m)}
data['shader_version']=unreal.EditorAssetLibrary.get_metadata_tag(m,'AAGShaderVersion')
(out/'material_resume_audit.json').write_text(json.dumps(data,indent=2))
unreal.log('Stage7 material read-only audit complete')
