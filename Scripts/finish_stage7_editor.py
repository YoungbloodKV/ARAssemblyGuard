"""Resume the two-request smoke plan, then verify both cached entry points."""
import sys,runpy,traceback
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unreal,stage4_common as u,stage7_runtime as rt

class FinalChecks:
    def __init__(self):
        audit=getattr(unreal,'_s7_audit',None)
        assert not audit or not audit.running
        assert u.read(rt.OUT/'editor_test_results.json')['status']=='passed'
        if audit and audit.env:audit.env.s.items={};audit.env=None
        self.phase=0;self.busy=False;self.running=True;self.rows=[]
        self.run_script('generate_factory_plan.py')
        self.handle=unreal.register_slate_post_tick_callback(self.tick)
    def run_script(self,name):
        old=sys.argv;sys.argv=[name]
        try:runpy.run_path(str(u.ROOT/'Scripts'/name),run_name='__main__')
        finally:sys.argv=old
    def tick(self,dt):
        if self.busy or not self.running:return
        self.busy=True
        try:
            runner=getattr(unreal,'_s7_runner',None)
            if runner and runner.running:return
            report=u.read(rt.OUT/'batch_execution.json')
            assert report['status']=='captures_complete_pending_visual_review',report
            self.rows.append({'step':['smoke_generation','smoke_cached_resume','benchmark_cached_resume'][self.phase],'result':report})
            if self.phase:
                assert report['new_captures']==0
                assert u.sha(rt.OUT/'render_budget.json')==self.budget_hash
            self.phase+=1
            if self.phase==3:
                unreal.unregister_slate_post_tick_callback(self.handle);self.running=False
                u.write(rt.OUT/'resume_test_results.json',{'status':'passed','checks':self.rows,'preservation':rt.preserve()})
                unreal.log('STAGE7 RESUME TESTS PASSED');return
            self.budget_hash=u.sha(rt.OUT/'render_budget.json')
            self.run_script('generate_factory_plan.py' if self.phase==1 else 'generate_stage6e.py')
        except Exception:
            unreal.unregister_slate_post_tick_callback(self.handle);self.running=False
            u.write(rt.OUT/'resume_test_results.json',{'status':'failed','checks':self.rows,'error':traceback.format_exc()})
            unreal.log_error(traceback.format_exc())
        finally:self.busy=False
unreal._s7_final_checks=FinalChecks()
