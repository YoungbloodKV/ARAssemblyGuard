"""Verify the completed live runner and save only its owned baseline materials."""
import hashlib
import unreal
import stage4_common as u
import stage6cd_runtime as runtime

r = getattr(unreal, '_s6_runner', None)
assert r and r.stage == 'D' and not r.running and r.env
env = r.env
assert env.kind == 'aviation'
assert env.s.level == '/Game/ARAssemblyGuard/Stage6D/aviation_Working'
assert u.equivalent(env.base, u.snapshot(env.s.items))
assert env.measure() == env.base_extra
preservation_before = runtime.preserve()
saved = []
for uid in runtime.spec.LAMPS:
    path = '/Game/ARAssemblyGuard/Stage6D/Materials/MI_' + uid
    material = unreal.load_asset(path)
    assert unreal.EditorAssetLibrary.get_metadata_tag(material, 'AAGOwner') == runtime.OWNER
    glow = unreal.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(material, 'Glow')
    assert abs(glow - 0.05) < 1e-5, (uid, glow)
    assert unreal.EditorAssetLibrary.save_loaded_asset(material), path
    disk = u.ROOT / ('Content/' + path.removeprefix('/Game/') + '.uasset')
    saved.append({'asset': path, 'glow': glow, 'sha256': hashlib.sha256(disk.read_bytes()).hexdigest()})
env.s.save()
assert u.equivalent(env.base, u.snapshot(env.s.items))
assert env.measure() == env.base_extra
u.write(runtime.OUT / 'final_editor_verification.json', {
    'execution': 'actual_Unreal_5.6.1',
    'level': env.s.level,
    'actor_count': len(env.s.items),
    'unique_actor_paths': len({a.get_path_name() for a in env.s.items.values()}),
    'baseline_actor_state_verified': True,
    'baseline_equipment_lighting_material_state_verified': True,
    'baseline_physical_state': env.measure(),
    'saved_owned_materials': saved,
    'preservation_before': preservation_before,
    'preservation_after': runtime.preserve(),
})
unreal.log('ARAssemblyGuard Stage6D final baseline verification and owned-material save PASSED.')
