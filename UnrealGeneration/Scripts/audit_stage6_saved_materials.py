"""Read-only semantic audit of Stage6A working materials saved between sessions."""
import unreal,json,hashlib
from pathlib import Path
root=Path(unreal.Paths.project_dir()).resolve();out=root/'Saved/ARAssemblyGuard/Stage6CD'
rows={}
for i in range(1,13):
    uid='L'+str(i).zfill(2);p='/Game/ARAssemblyGuard/Stage6A/Materials/MI_'+uid;m=unreal.load_asset(p)
    color=unreal.MaterialEditingLibrary.get_material_instance_vector_parameter_value(m,'Tint')
    values={k:unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(m,k) for k in ['Glow','AlbedoScale','Roughness','Metallic','Specular']}
    rows[uid]={'asset':p,'parameters':values,'Tint':[color.r,color.g,color.b,color.a],'owner':str(unreal.EditorAssetLibrary.get_metadata_tag(m,'AAGOwner'))}
(out/'saved_material_semantic_audit.json').write_text(json.dumps(rows,indent=2))
unreal.log('Stage6A saved working material audit complete; no assets changed.')
