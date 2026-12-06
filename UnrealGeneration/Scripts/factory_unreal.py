"""Deferred editor entry. CLI sets AAG_FACTORY_PLAN; console can pass request path."""
import os,sys,time,traceback
from pathlib import Path
import unreal
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import task_factory as f
request=Path(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].endswith('.json') else Path(os.environ['AAG_FACTORY_PLAN'])
p=f.read(request);f.require_plan(p);started=time.monotonic();running=False;runner=None;handle=None

def tick(dt):
    global running,runner,handle
    try:
        if not running:
            # ExecCmds can fire before the default map is ready. Do no scene work until deferred readiness.
            if time.monotonic()-started<20 or unreal.AssetRegistryHelpers.get_asset_registry().is_loading_assets():return
            if not unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world():return
            running=True
            import ar4_spec as spec,ar4_scene as scene,complexity_runtime as core
            from types import SimpleNamespace
            folder=request.parent;spec.REVISION=p['run_id'];spec.DATA=folder;spec.OUT=folder/'runtime';spec.ASSETS='/Game/ARAssemblyGuard/Generated/'+p['run_id'];spec.RENDER_LIMIT=p['render_ceiling'];spec.configure_paths()
            core.reg=spec;core.scene=scene;core.plan=SimpleNamespace(FRAMES=p['frames'],TASKS=p['tasks'],plan=lambda:p)
            core.run('proof');runner=unreal._x3_runner
        elif runner and not runner.running:
            unreal.unregister_slate_post_tick_callback(handle)
            state=f.read(request.parent/'runtime/execution.json')
            if state['status']=='failed':return
            out=f.export_candidate(request);unreal.log('TASK FACTORY actual capture/export complete; review required: '+str(out))
    except Exception:
        if handle:unreal.unregister_slate_post_tick_callback(handle)
        error=traceback.format_exc();f.write(request.parent/'runtime/execution.json',{'status':'failed','error':error});unreal.log_error(error)
handle=unreal.register_slate_post_tick_callback(tick)
unreal._aag_factory_entry={'handle':handle,'request':str(request)}
