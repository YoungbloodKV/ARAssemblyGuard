"""Read-only geometry/API inspection. Does not save or mutate Unreal assets."""
import json
from pathlib import Path
import unreal
root=Path(unreal.Paths.project_dir()).resolve()
out=root/'Saved/ARAssemblyGuard/Stage4C'
out.mkdir(parents=True,exist_ok=True)
data={'available':{name:hasattr(unreal,name) for name in ['ProceduralMeshLibrary','GeometryScript_AssetUtils','GeometryScript_MeshQueries','DynamicMesh']}}
lib=getattr(unreal,'ProceduralMeshLibrary',None)
if lib:
    inv=json.loads((root/'Saved/ARAssemblyGuard/Stage4B/static_mesh_inventory.json').read_text())
    for name,item in inv['assets'].items():
        mesh=unreal.load_asset(item['asset_path'])
        result=lib.get_section_from_static_mesh(mesh,0,0)
        data[name]={'vertices':[[v.x,v.y,v.z] for v in result[0]]}
for name in ['GeometryScript_AssetUtils','GeometryScript_MeshQueries','GeometryScript_ListUtilityFunctions']:
    cls=getattr(unreal,name,None)
    if cls:data[name]={m:getattr(cls,m).__doc__ for m in dir(cls) if any(t in m for t in ['copy_mesh_from_static_mesh','all_vertex_positions','convert_vector_list'])}
(out/'geometry_probe.json').write_text(json.dumps(data),encoding='utf-8')
unreal.log('AAG REGION PROBE COMPLETE')
