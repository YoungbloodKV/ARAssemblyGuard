"""Read-only Unreal asset inspection; writes reports, never assets."""
import hashlib
import json
from pathlib import Path
import unreal

ROOT=Path(unreal.Paths.project_dir()).resolve()
OUT=ROOT/'Saved/ARAssemblyGuard/Stage4B'
OUT.mkdir(parents=True,exist_ok=True)
PATHS={
 'model_1':'/Game/Fab/Electrical_transformer/electrical_transformer/StaticMeshes/electrical_transformer',
 'model_2':'/Game/Fab/Electrical_Wire/component3/StaticMeshes/component3',
}
def v(p): return [float(p.x),float(p.y),float(p.z)]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
registry=unreal.AssetRegistryHelpers.get_asset_registry()
sm=unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
options=unreal.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
def dependencies(package):
    seen=set()
    todo=[package]
    while todo:
        p=todo.pop()
        for dep in registry.get_dependencies(p,options):
            dep=str(dep)
            if dep.startswith('/Game/') and dep not in seen:
                seen.add(dep);todo.append(dep)
    return sorted(seen)
rows={}
for mid,path in PATHS.items():
    mesh=unreal.load_asset(path)
    if not isinstance(mesh,unreal.StaticMesh): raise RuntimeError('Missing required StaticMesh: '+path)
    bounds=mesh.get_bounding_box()
    slots=[]
    for slot in mesh.get_editor_property('static_materials'):
        mat=slot.material_interface
        slots.append({'slot_name':str(slot.material_slot_name),'material':mat.get_path_name() if mat else None})
    deps=dependencies(path)
    rows[mid]={'asset_path':path,'class':mesh.get_class().get_name(),'static_mesh_count':1,
       'bounding_box_local_cm':{'min':v(bounds.min),'max':v(bounds.max)},
       'dimensions_at_scale_1_cm':v(bounds.max-bounds.min),'local_pivot_cm':[0,0,0],
       'material_slots':slots,'dependencies':deps,
       'texture_references':[d for d in deps if '/Textures/' in d],
       'lod_count':sm.get_lod_count(mesh),'lod0_vertices':sm.get_number_verts(mesh,0),
       'simple_collision_count':sm.get_simple_collision_count(mesh),
       'convex_collision_count':sm.get_convex_collision_count(mesh),
       'collision_complexity':str(sm.get_collision_complexity(mesh)),
       'socket_names':None,
       'socket_query_note':'The raw StaticMesh Sockets property is protected in this installed Python API; no socket enumeration is claimed.',
       'independent_imported_parts':['whole StaticMesh only'],
       'subpart_control':'No separate subpart actors or skeletal hierarchy is implied by a single StaticMesh asset.'}
protected={}
for folder in ('Content','Dataset','Scripts','Saved/ARAssemblyGuard/Stage3','Saved/ARAssemblyGuard/Stage4A'):
    for p in (ROOT/folder).rglob('*'):
        rel=p.relative_to(ROOT).as_posix()
        if not p.is_file() or rel.startswith(('Content/ARAssemblyGuard/Stage4B/','Content/ARAssemblyGuard/Stage4C/','Content/ARAssemblyGuard/Stage4D/','Dataset/Stage4/')): continue
        if folder=='Scripts' and p.name not in ('create_assembly_scene.py','create_expanded_panel.py','generate_test_cases.py','STAGE2_README.txt','STAGE3_README.txt','STAGE4A_README.txt','test_connection.py'): continue
        if folder=='Content' and p.suffix not in ('.uasset','.umap'):continue
        protected[rel]=sha(p)
baseline=OUT/'protected_files_before.json'
if baseline.exists():
    original=json.loads(baseline.read_text())
    if any(not (ROOT/k).exists() or sha(ROOT/k)!=h for k,h in original.items()):
        raise RuntimeError('Earlier protected files changed since inspection baseline')
else:
    baseline.write_text(json.dumps(protected,indent=2))
previous=json.loads((ROOT/'Saved/ARAssemblyGuard/Stage4A/verification_report.json').read_text())
expanded=ROOT/'Content/ARAssemblyGuard/Stage4A/Prototype_Panel_Expanded.umap'
report={'engine':unreal.SystemLibrary.get_engine_version(),'assets':rows,
 'stage4a':{'map_exists':expanded.exists(),'hash_matches_completed_report':sha(expanded)==previous['expanded_map_sha256'],
            'previous_execution_status':previous['status'],'previous_actor_count':previous['actor_count']},
 'visual_geometry_review':'pending inspection renders','execution':'asset properties read inside Unreal Editor'}
(OUT/'static_mesh_inventory.json').write_text(json.dumps(report,indent=2,default=str))
unreal.log('AAG STAGE4 ASSET PROBE COMPLETE: two StaticMeshes loaded; metadata exported.')
