"""Exercise a completed Stage 6D resume without spending another render."""
import importlib
import unreal
import stage4_common as u
import stage6cd_plan
import stage6cd_runtime

importlib.reload(stage6cd_plan)
importlib.reload(stage6cd_runtime)
out = stage6cd_runtime.OUT
budget = u.read(out / 'render_budget.json')
actors_before = u.snapshot(u.collect())
stage6cd_runtime.run('D')
r = unreal._s6_runner
assert not r.running and not r.todo and r.env is None
assert budget == u.read(out / 'render_budget.json')
actors_after = u.snapshot(u.collect())
assert u.equivalent(actors_before, actors_after)
before = u.read(out / 'rerun_before.json')['files']
assert all(u.sha(u.ROOT / p) == h for p, h in before.items())
u.write(out / 'resume_verification.json', {
    'execution': 'actual_Unreal_5.6.1',
    'cached_frame_definitions': len(r.tasks),
    'new_captures': 0,
    'actor_snapshot_unchanged': True,
    'actor_count': len(actors_after),
    'dataset_and_owned_asset_files_unchanged': len(before),
    'render_budget_unchanged': True,
    'preservation': stage6cd_runtime.preserve(),
})
unreal.log('ARAssemblyGuard Stage6D cached resume PASSED: zero renders, actors and dataset unchanged.')
