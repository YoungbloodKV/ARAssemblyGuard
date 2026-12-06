"""Bounded, resumable, asynchronous actual Unreal captures for Revision03."""
import json,time,traceback,copy,gc
from pathlib import Path
import unreal,stage4_common as u,stage7_runtime as old,stage7_factory as factory
import complexity_registry as reg,complexity_plan as plan,complexity_scene as scene

def preserve():
    protected=u.read(reg.OUT/'protected_checkpoint.json')
    changed=[p for p,h in protected.items() if not (u.ROOT/p).is_file() or u.sha(u.ROOT/p)!=h]
    assert not changed,('Protected Stage7 checkpoint changed',changed)
    return {'files_checked':len(protected),'all_byte_identical':True,'includes_frozen_120_task_benchmark':True}
def record_path(f):return reg.OUT/'records'/(f['key']+'.json')
def image_path(f):return reg.DATA/'images'/('im_'+f['key'][2:]+'.png')
def valid(f):
    try:
        r=u.read(record_path(f));return r['definition_sha256']==factory.digest(f) and r['state_restored'] and u.sha(image_path(f))==r['png']['sha256']
    except (OSError,ValueError,KeyError):return False
def release():
    for name in ['_s7_runner','_s7_audit','_x3_runner']:
        previous=getattr(unreal,name,None)
        if previous:
            assert not previous.running,'Existing workflow active'
            if getattr(previous,'env',None):previous.env.s.items={};previous.env=None
    old.old.release();gc.collect()

class Runner:
    def __init__(self,phase,only=None):
        self.env=None;self.running=True;self.busy=False;self.index=0;self.handle=None;self.phase_name=phase
        self.frames=[f for f in plan.FRAMES.values() if phase=='all' or f['phase']==phase]
        if only:self.frames=[f for f in self.frames if f['name'] in only]
        self.frames.sort(key=lambda f:(f['configuration']['environment'],list(plan.FRAMES).index(f['name'])))
        self.todo=[f for f in self.frames if not valid(f)];self.phase='apply'
        for f in self.todo:
            if image_path(f).exists():raise RuntimeError('Existing image has no valid checkpoint: choose a new immutable frame definition')
        self.budget_path=reg.OUT/'render_budget.json'
        self.budget=u.read(self.budget_path) if self.budget_path.exists() else {'ceiling':reg.RENDER_LIMIT,'attempts':[]}
        if len(self.budget['attempts'])+len(self.todo)>self.budget['ceiling']:raise RuntimeError('Explicit render ceiling reached')
        reg.OUT.mkdir(parents=True,exist_ok=True);(reg.DATA/'images').mkdir(parents=True,exist_ok=True)
        u.write(reg.OUT/'plan.json',plan.plan());u.write(reg.OUT/'registry.json',reg.registry())
        if not self.todo:self.finish();return
        self.handle=unreal.register_slate_post_tick_callback(self.tick)
    def tick(self,dt):
        if self.busy or not self.running:return
        self.busy=True
        try:self.step()
        except Exception:
            error=traceback.format_exc()
            if self.handle:unreal.unregister_slate_post_tick_callback(self.handle)
            self.running=False
            try:
                if self.env:self.env.reset();self.env.save()
            except Exception:error+='\nRESTORE ERROR\n'+traceback.format_exc()
            u.write(reg.OUT/'execution.json',{'status':'failed','phase':self.phase_name,'index':self.index,'error':error})
            unreal.log_error(error)
        finally:self.busy=False
    def step(self):
        f=self.todo[self.index];cfg=f['configuration']
        if self.phase=='apply':
            if not self.env or self.env.kind!=cfg['environment']:
                if self.env:self.env.reset();self.env.save();self.env.s.items={};self.env=None;gc.collect()
                self.env=scene.Environment(cfg['environment'])
            self.env.apply_extension(cfg);self.env.s.view('f7_camera');unreal.AutomationLibrary.finish_loading_before_screenshot()
            self.active=u.snapshot(self.env.s.items);self.physical=self.env.measure();self.extra=self.env.extra_record();self.camera=self.env.camera_record()
            self.since=time.monotonic();self.ticks=0;self.phase='settle'
            u.write(reg.OUT/'execution.json',{'status':'running','phase':'settle','frame':f['name'],'completed':self.index,'planned_new':len(self.todo)})
        elif self.phase=='settle':
            self.ticks+=1
            if self.ticks<150 or time.monotonic()-self.since<8:return
            self.check_state()
            self.file=image_path(f);self.previous=self.file.stat().st_mtime_ns if self.file.exists() else None
            self.budget['attempts'].append({'key':f['key'],'name':f['name'],'attempt':len(self.budget['attempts'])+1});u.write(self.budget_path,self.budget)
            self.capture=unreal.AutomationLibrary.take_high_res_screenshot(1600,900,str(self.file),camera=self.env.s.items['f7_camera'],delay=2.)
            assert self.capture;self.since=time.monotonic();self.last=None;self.stable=0;self.phase='capture'
        else:
            if time.monotonic()-self.since>180:raise RuntimeError('Screenshot timeout; keep editor unminimized and resume after checking the pending file')
            if not self.capture.is_task_done() or not self.file.exists():return
            st=self.file.stat();stamp=(st.st_mtime_ns,st.st_size)
            if st.st_mtime_ns==self.previous:return
            self.stable=self.stable+1 if stamp==self.last else 0;self.last=stamp
            if self.stable<3:return
            self.check_state();png=u.check_png(self.file)
            r={'frame_key':f['key'],'definition_sha256':factory.digest(f),'image':str(self.file),'png':png,
               'execution':'actual_Unreal_5.6.1','configuration':cfg,'physical_state':self.physical,'extra':self.extra,'camera':self.camera,
               'physical_fingerprint':self.extra['physical_fingerprint'],'evidence_review':'pending','state_restored':False}
            self.env.reset();assert u.equivalent(self.env.base,u.snapshot(self.env.s.items));assert self.env.measure()==self.env.base_extra
            r['state_restored']=True;u.write(record_path(f),r);self.index+=1;self.phase='apply'
            if self.index==len(self.todo):self.finish()
    def check_state(self):
        assert u.equivalent(self.active,u.snapshot(self.env.s.items)),'Actor changed during render'
        assert self.physical==self.env.measure(),'Instrument state changed during render'
        assert self.extra==self.env.extra_record(),'Optical/virtual state changed during render'
        assert self.camera==self.env.camera_record(),'Camera changed during render'
    def finish(self):
        if self.handle:unreal.unregister_slate_post_tick_callback(self.handle)
        if self.env:self.env.reset();self.env.save()
        self.running=False
        u.write(reg.OUT/'execution.json',{'status':'captures_complete_pending_visual_review','phase':self.phase_name,'new_captures':len(self.todo),
           'checked_definitions':len(self.frames),'actual_capture_records':len(list((reg.OUT/'records').glob('*.json'))),
           'render_attempts':len(self.budget['attempts']),'render_ceiling':reg.RENDER_LIMIT,'preservation':preserve()})
        unreal.log('COMPLEXITY03 CAPTURES COMPLETE; visual review still required')

def run(phase='proof',only=None):
    release();preserve()
    if phase=='all':assert u.read(reg.OUT/'proof_gate.json')['passed'],'Proof review required before expanding capture batch'
    # Route inherited runtime bookkeeping into the separate revision as well as its assets.
    old.OUT=reg.OUT;old.DATA=reg.DATA;old.preserve=preserve
    unreal._x3_runner=Runner(phase,only)
