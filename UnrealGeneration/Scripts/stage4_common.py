"""Shared UE 5.6.1 utilities for Stages 4B-D. No external packages."""
import hashlib,json,math,runpy,time,traceback
from pathlib import Path
import unreal
ROOT=Path(unreal.Paths.project_dir()).resolve()
SAVED=ROOT/'Saved/ARAssemblyGuard'
SIZE=(1600,900)
# Read existing, proven pure validation helpers without running its generator.
_old=runpy.run_path(str(ROOT/'Scripts/generate_test_cases.py'),run_name='aag_validation_helpers')
snapshot=_old['snapshot']; equivalent=_old['equivalent']; check_png=_old['check_png']
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,data):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf-8');tmp.replace(p)
def xyz(v): return [float(v.x),float(v.y),float(v.z)]
def rr(r): return (r.pitch,r.yaw,r.roll)
def original_check():
    hashes=read(SAVED/'Stage4B/protected_files_before.json')
    changed=[p for p,h in hashes.items() if not (ROOT/p).exists() or sha(ROOT/p)!=h]
    if changed:raise RuntimeError('Protected files changed: '+str(changed))
    return {'protected_file_count':len(hashes),'all_unchanged':True}

def collect():
    result={}
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        ids=[str(t)[7:] for t in a.tags if str(t).startswith('AAG.ID:')]
        if len(ids)!=1 or ids[0] in result:raise RuntimeError('Missing/duplicate actor stable ID: '+a.get_actor_label())
        result[ids[0]]=a
    return result

def release():
    for key in ('_aag4_scene','_aag4_capture','_aag4_factory'):
        old=getattr(unreal,key,None)
        if old and getattr(old,'running',False):raise RuntimeError('A Stage 4 workflow is still running')
        if old and hasattr(old,'items'):old.items={}
        if old and hasattr(old,'scene'):old.scene=None
        if old and hasattr(old,'task'):old.task=None

def finish_owned_baseline():
    """Persist only our new B/C map after a verified restoration, before switching."""
    cap=getattr(unreal,'_aag4_capture',None)
    if cap and not cap.running and cap.scene:
        cap.scene.require()
        if not equivalent(cap.baseline,snapshot(cap.scene.items)):raise RuntimeError('Unsaved edits differ from capture baseline')
        if not cap.scene.ls.save_current_level():raise RuntimeError('Cannot finalize restored owned map')

class Scene:
    def __init__(self,level,owner,template=None):
        self.level=level;self.owner=owner;self.items={};self.used=set()
        self.es=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
        self.ls=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
        self.eal=unreal.EditorAssetLibrary
        if self.ls.is_in_play_in_editor():raise RuntimeError('Stop Play In Editor')
        if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():raise RuntimeError('Save current map edits before running')
        self.ls.eject_pilot_level_actor()
        if self.eal.does_asset_exist(level):
            if not self.ls.load_level(level):raise RuntimeError('Cannot load '+level)
            if self.eal.get_metadata_tag(self.world(),'AAGOwner')!=owner:raise RuntimeError('Refusing unowned destination '+level)
        else:
            ok=self.ls.new_level_from_template(level,template) if template else self.ls.new_level(level)
            if not ok:raise RuntimeError('Cannot create '+level)
            self.eal.set_metadata_tag(self.world(),'AAGOwner',owner)
            self.ls.save_current_level()
        self.items=collect()
        self.materials={n:unreal.load_asset('/Game/ARAssemblyGuard/Stage2/Materials/M_'+n) for n in
                        ('Paint','Backplate','Steel','White','Black','Orange','Blue','Red','Green','Yellow','Concrete','Wall','Cyan','Labels')}
        if not all(self.materials.values()):raise RuntimeError('Missing shared existing materials')
        self.shapes={s:unreal.load_asset('/Engine/BasicShapes/'+s) for s in ('Cube','Cylinder','Cone','Sphere')}

    def world(self):return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    def require(self):
        if self.world().get_path_name().split('.')[0]!=self.level:raise RuntimeError('Active level changed')
    def actor(self,uid,cls,p,r=(0,0,0),parent=None):
        self.require()
        if uid in self.used:raise RuntimeError('Repeated specification '+uid)
        self.used.add(uid)
        a=self.items.get(uid)
        if a and self.owner not in [str(t) for t in a.tags]:raise RuntimeError('ID collision '+uid)
        rotation=unreal.Rotator(pitch=r[0],yaw=r[1],roll=r[2])
        if not a:a=self.es.spawn_actor_from_class(cls,unreal.Vector(*p),rotation)
        if not a:raise RuntimeError('Spawn failed '+uid)
        self.items[uid]=a
        a.set_actor_label('AAG_'+uid);a.set_editor_property('tags',[self.owner,'AAG.ID:'+uid])
        a.set_folder_path(self.owner+'/'+uid.split('_')[0])
        a.root_component.set_mobility(unreal.ComponentMobility.MOVABLE)
        a.set_actor_location(unreal.Vector(*p),False,False);a.set_actor_rotation(rotation,False)
        a.set_actor_scale3d(unreal.Vector(1,1,1));a.set_actor_hidden_in_game(False);a.set_is_temporarily_hidden_in_editor(False)
        for icon in a.get_components_by_class(unreal.BillboardComponent):icon.set_hidden_in_game(True,False)
        if parent:
            rule=unreal.AttachmentRule.KEEP_WORLD;a.attach_to_actor(self.items[parent],'',rule,rule,rule,False)
        return a
    def group(self,uid,p=(0,0,0),parent=None):
        a=self.actor(uid,unreal.StaticMeshActor,p,parent=parent);a.static_mesh_component.set_static_mesh(None);return a
    def mesh(self,uid,p,size,mat,shape='Cube',r=(0,0,0),parent=None):
        a=self.actor(uid,unreal.StaticMeshActor,p,r,parent)
        a.static_mesh_component.set_static_mesh(self.shapes[shape]);a.static_mesh_component.set_material(0,self.materials[mat])
        a.set_actor_scale3d(unreal.Vector(*(v/100 for v in size)));return a
    def imported(self,uid,path,base,scale=1,yaw=0):
        mesh=unreal.load_asset(path)
        if not isinstance(mesh,unreal.StaticMesh):raise RuntimeError('Required asset unavailable '+path)
        a=self.actor(uid,unreal.StaticMeshActor,base,(0,yaw,0))
        a.static_mesh_component.set_static_mesh(mesh);a.set_actor_scale3d(unreal.Vector(scale,scale,scale))
        b=mesh.get_bounding_box();anchor=unreal.Vector((b.min.x+b.max.x)/2,(b.min.y+b.max.y)/2,b.min.z)
        placed=unreal.MathLibrary.transform_location(a.get_actor_transform(),anchor)
        a.set_actor_location(a.get_actor_location()+unreal.Vector(*base)-placed,False,False)
        return a
    def text(self,uid,value,p,size=12,color=(230,238,240),parent=None):
        a=self.actor(uid,unreal.TextRenderActor,p,(0,-90,0),parent)
        c=a.get_component_by_class(unreal.TextRenderComponent);c.set_text(value);c.set_world_size(size)
        c.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER);c.set_vertical_alignment(unreal.VerticalTextAligment.EVRTA_TEXT_CENTER)
        c.set_text_render_color(unreal.Color(r=color[0],g=color[1],b=color[2],a=255));c.set_text_material(self.materials['Labels']);return a
    def sign(self,uid,value,p,width=240,height=32,size=12,mat='Black',color=(230,238,240),parent=None):
        self.group(uid,p,parent);self.mesh(uid+'_back',p,(width,3,height),mat,parent=uid)
        self.text(uid+'_text',value,(p[0],p[1]-1.7,p[2]),size,color,uid)
    def camera(self,uid,p,target,fov=45):
        r=unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*p),unreal.Vector(*target))
        a=self.actor(uid,unreal.CameraActor,p,rr(r));c=a.get_component_by_class(unreal.CameraComponent)
        c.set_field_of_view(fov);c.set_aspect_ratio(16/9);c.set_editor_property('constrain_aspect_ratio',True)
        pp=c.get_editor_property('post_process_settings')
        for key,value in {'override_auto_exposure_method':True,'auto_exposure_method':unreal.AutoExposureMethod.AEM_MANUAL,
          'override_auto_exposure_bias':True,'auto_exposure_bias':-7.,'override_auto_exposure_apply_physical_camera_exposure':True,
          'auto_exposure_apply_physical_camera_exposure':False,'override_bloom_intensity':True,'bloom_intensity':0.1}.items():pp.set_editor_property(key,value)
        c.set_editor_property('post_process_settings',pp);c.set_editor_property('post_process_blend_weight',1.)
        return a
    def light(self,uid,p,target,intensity=30000,width=500):
        r=unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*p),unreal.Vector(*target))
        a=self.actor(uid,unreal.RectLight,p,rr(r));c=a.get_component_by_class(unreal.RectLightComponent)
        c.set_editor_property('intensity_units',unreal.LightUnits.LUMENS);c.set_intensity(intensity)
        c.set_editor_property('source_width',width);c.set_editor_property('source_height',width)
        c.set_editor_property('attenuation_radius',4000);c.set_editor_property('use_temperature',True);c.set_temperature(5500)
    def show(self,uid,visible):
        root=self.items[uid]
        for a in self.items.values():
            p=a
            while p:
                if p==root:
                    a.set_actor_hidden_in_game(not visible);a.set_is_temporarily_hidden_in_editor(not visible);break
                p=p.get_attach_parent_actor()
    def text_value(self,uid,value):self.items[uid].get_component_by_class(unreal.TextRenderComponent).set_text(value)
    def save(self):
        owned={k for k,a in self.items.items() if self.owner in [str(t) for t in a.tags]}
        if owned!=self.used:raise RuntimeError('Unexpected or stale generated actors: '+str(owned^self.used))
        self.items=collect()
        if not self.ls.save_current_level():raise RuntimeError('Save failed')
    def view(self,uid):
        self.es.clear_actor_selection_set();self.ls.pilot_level_actor(self.items[uid]);self.ls.set_exact_camera_view(True)
        self.ls.editor_set_game_view(True);self.ls.editor_invalidate_viewports()

def restore(items,baseline):
    def depth(uid):
        n=0;p=baseline[uid]['parent']
        while p:n+=1;p=baseline[p]['parent']
        return n
    for uid in sorted(items,key=depth):
        a=items[uid];s=baseline[uid];r=s['rotation']
        a.set_actor_location(unreal.Vector(*s['location']),False,False)
        a.set_actor_rotation(unreal.Rotator(pitch=r[0],yaw=r[1],roll=r[2]),False);a.set_actor_scale3d(unreal.Vector(*s['scale']))
        a.set_actor_hidden_in_game(s['hidden']);a.set_is_temporarily_hidden_in_editor(s['hidden_editor']);a.set_editor_property('tags',s['tags'])
        for c in a.get_components_by_class(unreal.SceneComponent):
            cs=s['components'][c.get_name()];c.set_visibility(cs['visible'],False);c.set_hidden_in_game(cs['hidden_in_game'],False)
        tc=a.get_component_by_class(unreal.TextRenderComponent)
        if tc:tc.set_text(s['text']);tc.set_world_size(s['text_size'])
    if not equivalent(baseline,snapshot(items)):raise RuntimeError('Scene restoration mismatch')

class Captures:
    def __init__(self,scene,jobs,folder,report_name='verification_report.json',on_finish=None):
        self.scene=scene;self.jobs=jobs;self.folder=Path(folder);self.folder.mkdir(parents=True,exist_ok=True)
        self.report_name=report_name;self.on_finish=on_finish;self.index=0;self.phase='apply';self.running=True;self.task=None
        self.baseline=snapshot(scene.items);self.report={'status':'running','level':scene.level,'resolution':list(SIZE),'captures':[],
          'visual_review':'pending','scene_actor_count':len(scene.items),'engine':unreal.SystemLibrary.get_engine_version()}
        self.handle=unreal.register_slate_post_tick_callback(self.tick);unreal._aag4_capture=self
        write(self.folder/report_name,self.report)
    def tick(self,delta):
        try:self.step()
        except Exception:
            self.report.update(status='failed',error=traceback.format_exc());self.stop()
            try:restore(self.scene.items,self.baseline)
            except Exception:pass
            write(self.folder/self.report_name,self.report);unreal.log_error(self.report['error'])
    def stop(self):
        unreal.unregister_slate_post_tick_callback(self.handle);self.running=False
    def step(self):
        self.scene.require();job=self.jobs[self.index]
        if self.phase=='apply':
            restore(self.scene.items,self.baseline)
            if job.get('apply'):job['apply']()
            self.scene.view(job['camera']);unreal.AutomationLibrary.finish_loading_before_screenshot()
            self.active=snapshot(self.scene.items);self.since=time.monotonic();self.frames=0;self.phase='settle'
        elif self.phase=='settle':
            self.frames+=1
            if self.frames<100 or time.monotonic()-self.since<4:return
            if not equivalent(self.active,snapshot(self.scene.items)):raise RuntimeError('Editor changed during settle')
            self.file=self.folder/job['file'];self.file.parent.mkdir(parents=True,exist_ok=True)
            self.old=self.file.stat().st_mtime_ns if self.file.exists() else None
            self.task=unreal.AutomationLibrary.take_high_res_screenshot(*SIZE,str(self.file),camera=self.scene.items[job['camera']],delay=2.)
            if not self.task:raise RuntimeError('No screenshot task')
            self.last=None;self.stable=0;self.since=time.monotonic();self.phase='capture'
        else:
            if time.monotonic()-self.since>120:raise RuntimeError('Screenshot timeout')
            if not self.task.is_task_done() or not self.file.exists():return
            st=self.file.stat()
            if st.st_mtime_ns==self.old:return
            stamp=(st.st_mtime_ns,st.st_size);self.stable=self.stable+1 if stamp==self.last else 0;self.last=stamp
            if self.stable<3:return
            png=check_png(self.file)
            if not equivalent(self.active,snapshot(self.scene.items)):raise RuntimeError('Editor changed during capture')
            if job.get('record'):job['record'](png)
            restore(self.scene.items,self.baseline)
            self.report['captures'].append({'file':job['file'],'camera':job['camera'],'png':png,'state_restored':True})
            self.index+=1;self.phase='apply'
            if self.index==len(self.jobs):
                self.stop();self.report.update(status='complete',preservation=original_check(),all_restored=True)
                write(self.folder/self.report_name,self.report)
                if self.on_finish:self.on_finish(self)
                unreal.log('AAG STAGE4 CAPTURES COMPLETE: '+str(len(self.jobs))+' images at '+str(self.folder))
            else:write(self.folder/self.report_name,self.report)
