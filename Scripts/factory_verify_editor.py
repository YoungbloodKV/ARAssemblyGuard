"""Actual editor state reproducibility and package dependencies; no screenshots."""
import copy,unreal,task_factory as f,ar4_reference as ref,stage4_common as u,complexity_runtime as core
from pathlib import Path
runner=unreal._x3_runner
assert not runner.running and runner.env
s=runner.env;request=Path(unreal._aag_factory_entry['request']);p=f.read(request);out=request.parent/'runtime'
def measure(plan):
    states=[]
    for frame in plan['frames'].values():
        cfg=frame['configuration'];s.apply_extension(cfg)
        states.append({'configuration':cfg,'physical_state':s.measure(),'extra':s.extra_record(),'camera':s.camera_record()})
    return states
try:
    a=measure(p);b=measure(f.plan(p['configuration']));other=f.plan({**p['configuration'],'seed':p['configuration']['seed']+1});c=measure(other)
    assert a==b,'Same seed produced different measured scene state'
    assert a[0]['extra']['background_root_cm']!=c[0]['extra']['background_root_cm'],'Seed did not move actual environment geometry'
    assert a[-1]['extra']['virtual_geometry'][0]['anchor_cm']!=c[-1]['extra']['virtual_geometry'][0]['anchor_cm'],'Seed did not vary actual AR displacement'
    ra=ref.calculate(p['tasks'][0],a);rb=ref.calculate(p['tasks'][0],b);rc=ref.calculate(other['tasks'][0],c);assert ra['reference_answer']==rb['reference_answer']
    lights=measure(f.plan({**p['configuration'],'lighting':'side'}));assert [ref.physical(x) for x in a]==[ref.physical(x) for x in lights]
    f.write(out/'reproducibility.json',{'passed':True,'same_seed_measured_state_equal':True,'same_seed_reference_equal':True,'different_seed_actual_background_and_virtual_positions':True,'lighting_preserves_physical_state':True,'seed_a':p['configuration']['seed'],'seed_b':other['configuration']['seed'],'background_a':a[0]['extra']['background_root_cm'],'background_b':c[0]['extra']['background_root_cm'],'virtual_a':a[-1]['extra']['virtual_geometry'][0]['anchor_cm'],'virtual_b':c[-1]['extra']['virtual_geometry'][0]['anchor_cm'],'renderer_pixel_identical_tested':False,'method':'Actual editor apply/readback, no additional renders.'})
finally:s.reset();assert u.equivalent(s.base,u.snapshot(s.s.items));s.save()
registry=unreal.AssetRegistryHelpers.get_asset_registry();options=unreal.AssetRegistryDependencyOptions(include_hard_package_references=True,include_soft_package_references=True)
roots=list(core.old.SOURCES.values())
for directory in ['Stage2/Materials','Stage5A/Materials']:
    roots+=list(unreal.EditorAssetLibrary.list_assets('/Game/ARAssemblyGuard/'+directory,recursive=True,include_folder=False))
queue=[x.split('.')[0] for x in roots];seen=set()
while queue:
    asset=queue.pop()
    if asset in seen or not asset.startswith('/Game/'):continue
    seen.add(asset)
    queue.extend(str(x) for x in registry.get_dependencies(asset,options))
f.write(out/'factory_asset_dependencies.json',{'roots':roots,'game_packages':sorted(seen),'engine_packages':'Supplied by a separately licensed Unreal Engine 5.6.1 installation; not redistributed.'})
f.write(out/'post_verify_preservation.json',core.preserve())
unreal.log('FACTORY REPRODUCIBILITY AND DEPENDENCY AUDIT COMPLETE')
