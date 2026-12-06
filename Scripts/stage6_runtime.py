"""Nonblocking Stage6 capture on owned copies. Never rebuild source environments."""
import copy,hashlib,json,math,time,traceback
from pathlib import Path
import unreal
import stage4_common as u
import stage5_aviation as av
import stage5_spec as avspec
import checkpoint_environments as cp
import stage6_plan as plan
OUT=u.ROOT/'Saved/ARAssemblyGuard/Stage6'
OWNER='ARAssemblyGuard.Stage6.v1'
def preserve():
    old=u.read(OUT/'protected_before.json');bad=[p for p,h in old.items() if not (u.ROOT/p).exists() or u.sha(u.ROOT/p)!=h]
    if bad:raise RuntimeError('Protected file changed: '+str(bad))
    return {'checked':len(old),'unchanged':True}
def release():
    old=getattr(unreal,'_s6_runner',None)
    if old and old.running:raise RuntimeError('Stage6 still running')
    if old and old.env:old.env.s.items={};old.env=None
    old=getattr(unreal,'_checkpoint_factory',None)
    if old and old.running:raise RuntimeError('Checkpoint still running')
    if old and old.env:old.env.s.items={};old.env=None
    for k in ['_checkpoint_scene','_checkpoint_editor_environment','_aag5_scene']:
        old=getattr(unreal,k,None)
        if old:
            if hasattr(old,'s'):old.s.items={}
            elif hasattr(old,'items'):old.items={}
    old=getattr(unreal,'_aag5_capture',None)
    if old:
        if old.running:raise RuntimeError('Stage5A still capturing')
        old.scene=None;old.task=None
    u.release()

class Environment:
    def __init__(self,kind,stage):
        self.kind=kind;self.stage=stage
        src=avspec.LEVEL if kind=='aviation' else '/Game/ARAssemblyGuard/'+cp.LEVELS[kind]
        level='/Game/ARAssemblyGuard/Stage6'+stage+'/'+kind+'_Working'
        unreal.EditorAssetLibrary.make_directory(level.rsplit('/',1)[0])
        self.s=u.Scene(level,OWNER,src);s=self.s
        for key in ['Panel','Rubber','Rim','Dial','Engraving','Needle','AR','Mirror','GlareEmitter']:
            s.materials[key]=unreal.load_asset('/Game/ARAssemblyGuard/Stage5A/Materials/MI_'+key)
        s.materials['Labels']=unreal.load_asset('/Game/ARAssemblyGuard/Stage5A/Materials/M_Text')
        if kind=='aviation':
            for uid in avspec.LAMPS:
                path='/Game/ARAssemblyGuard/Stage6A/Materials/MI_'+uid
                if not s.eal.does_asset_exist(path):
                    m=s.eal.duplicate_asset('/Game/ARAssemblyGuard/Stage5A/Materials/MI_'+uid,path)
                    s.eal.set_metadata_tag(m,'AAGOwner',OWNER);s.eal.save_loaded_asset(m)
                else:
                    m=unreal.load_asset(path)
                    if s.eal.get_metadata_tag(m,'AAGOwner')!=OWNER:raise RuntimeError('Unowned Stage6 material')
                s.materials[uid]=m;s.items[uid+'_lens'].static_mesh_component.set_material(0,m)
            av.configure(s,avspec.BASE);self.e=None;self.slots={}
        else:
            d=u.read(cp.OUT/kind/'inventory.json');self.e=cp.Environment.__new__(cp.Environment)
            self.e.kind=kind;self.e.s=s;self.e.parts=d['parts'];self.e.ports=d['ports'];self.e.lamps=d['lamps'];self.e.cables=d['rules']['required_connections']
            self.slots={}
            for uid,p in d['parts'].items():
                if p['kind']=='module':
                    rack='R1' if uid[0]=='A' else 'R2';slot=rack+'-S'+uid[1:]
                    self.slots[slot]={'required_module':uid,'position':p['baseline_position_cm'],'rack':rack}
        self.setup();s.used=set();self.setup() # stable-ID upsert, only new props
        self.base=u.snapshot(s.items)
        if self.e:self.e.nominal=self.base
        self.default_materials={uid:s.items[uid].static_mesh_component.get_material(0) for uid in s.items if '_seg' in uid and isinstance(s.items[uid],unreal.StaticMeshActor)}
        self.reset();s.save()
        self.base_extra=self.measure()
        u.write(OUT/(stage+'_'+kind+'_setup.json'),{'level':level,'source':src,'actor_count':len(s.items),'unique_ids':True,
          'slots':self.slots,'new_actor_ids':sorted(s.used),'preservation':preserve()})
    def setup(self):
        s=self.s;s.group('s6_background')
        cx=275 if self.kind=='aviation' else (325 if self.kind=='avionics' else 245)
        for n,sign in enumerate([-1,1]):
            x=cx*sign;pfx='s6_bg'+str(n)
            s.mesh(pfx+'_rack',(x,100,165),(96,16,280),'Panel',parent='s6_background')
            for dx in (-50,50):s.mesh(pfx+'_post'+str(dx),(x+dx,70,165),(5,65,280),'Rim',parent='s6_background')
            for j,z in enumerate([150,220]):
                s.mesh(pfx+'_spare'+str(j),(x,60,z),(80,35,42),'Panel',parent='s6_background')
                s.sign(pfx+'_label'+str(j),'SPARE '+str(n+1)+str(j+1),(x,39,z+5),70,12,7,'Rubber',parent='s6_background')
                av.cylinder(s,pfx+'_socket'+str(j),(x+20,37,z-10),10,5,'Rubber','s6_background')
                s.mesh(pfx+'_lamp'+str(j),(x-29,35,z+12),(8,5,8),'Orange' if j else 'Green','Sphere',parent='s6_background')
                s.text(pfx+'_bgid'+str(j),'BG'+str(n*2+j+1),(x-29,31,z+23),5,parent='s6_background')
            s.mesh(pfx+'_bench',(x,5,85),(115,125,8),'Rim',parent='s6_background')
            for dx in (-45,45):s.mesh(pfx+'_leg'+str(dx),(x+dx,10,40),(7,80,80),'Panel',parent='s6_background')
            s.mesh(pfx+'_tool',(x,0,93),(35,8,6),'Rubber',parent='s6_background')
            av.line(s,pfx+'_loose1',(x-30,-50,95),(x+20,-60,105),3,'Blue','s6_background')
            av.line(s,pfx+'_loose2',(x+20,-60,105),(x+35,-50,80),3,'Blue','s6_background')
        s.show('s6_background',False)
        s.group('s6_overlap');s.mesh('s6_overlap_pole',(-110,-85,175),(7,7,115),'Rim',parent='s6_overlap');s.show('s6_overlap',False)
        s.sign('s6_aux_claim','',(-105,-45,345),180,24,12,'Rubber',(120,245,255));s.show('s6_aux_claim',False)
        for n in range(3):
            p='s6_block'+str(n);s.group(p);s.mesh(p+'_body',(0,-100,180),(100,8,100),'Panel',parent=p)
            s.text(p+'_label','',(0,-106,180),8,parent=p);s.show(p,False)
        for n in range(2):
            p='s6_ar'+str(n);s.group(p)
            mat='AR' if n==0 else 'Orange'
            for ix in [-1,1]:
                for iz in [-1,1]:
                    s.mesh(p+f'_h{ix}{iz}',(0,0,0),(12,1,1.5),mat,parent=p)
                    s.mesh(p+f'_v{ix}{iz}',(0,0,0),(1.5,1,10),mat,parent=p)
            av.line(s,p+'_shaft',(0,0,0),(0,0,20),1.8,mat,p)
            s.mesh(p+'_head',(0,0,0),(7,7,10),mat,'Cone',parent=p)
            s.sign(p+'_banner','INSPECT',(0,-90,345),220,22,12,'Rubber',(120,245,255) if n==0 else (255,210,80),p)
            s.show(p,False)
        for slot,d in self.slots.items():
            x,y,z=d['position'];uid=d['required_module']
            s.sign('s6_slot_'+slot,slot,(x,-46,z-30),68,8,5,'Rubber')
            for n,dx in [(1,-33),(2,33)]:s.text('s6_fast_'+uid+str(n),'F'+str(n),(x+dx,-46,z-23),4,parent=uid)
            s.mesh('s6_top_'+uid,(x+28,-36,z+12),(5,3,6),'Engraving','Cone',parent=uid)
        s.camera('s6_camera',(0,-900,250),(0,0,175),46)
    def reset(self):
        s=self.s
        if self.kind=='aviation':av.configure(s,avspec.BASE)
        elif hasattr(self,'base'):self.e.reset()
        if hasattr(self,'base'):u.restore(s.items,self.base)
        for uid,mat in getattr(self,'default_materials',{}).items():s.items[uid].static_mesh_component.set_material(0,mat)
        cc=s.items['s6_camera'].get_component_by_class(unreal.CameraComponent);cc.set_field_of_view(46.)
        pp=cc.get_editor_property('post_process_settings');pp.set_editor_property('auto_exposure_bias',-7.);cc.set_editor_property('post_process_settings',pp)
    def apply(self,t):
        self.reset();s=self.s;cfg=t['config']
        if self.kind=='aviation':av.configure(s,cfg.get('equipment',avspec.BASE))
        else:self.e.apply(cfg.get('equipment',{}))
        s.show('s6_background',cfg.get('background',False));s.show('s6_overlap',cfg.get('overlap',False))
        for n,b in enumerate(cfg.get('blocks',[])):
            p='s6_block'+str(n);s.show(p,True);a=s.items[p+'_body'];a.set_actor_location(unreal.Vector(*b['position']),False,False);a.set_actor_scale3d(unreal.Vector(*(v/100 for v in b['size'])))
            s.items[p+'_label'].set_actor_location(unreal.Vector(b['position'][0],b['position'][1]-b['size'][1]/2-2,b['position'][2]),False,False);s.text_value(p+'_label',b.get('label',''))
        for cable,mat in cfg.get('cable_colors',{}).items():
            for n in range(5):s.items[cable+'_seg'+str(n)].static_mesh_component.set_material(0,s.materials[mat])
        for n,c in enumerate(cfg.get('ar',[])):self.overlay(n,c)
        camera=t['camera'];a=s.items['s6_camera'];cc=a.get_component_by_class(unreal.CameraComponent)
        if isinstance(camera,str):
            src=s.items[('Camera_'+camera) if self.kind=='aviation' else camera];srccomp=src.get_component_by_class(unreal.CameraComponent)
            a.set_actor_location(src.get_actor_location(),False,False);a.set_actor_rotation(src.get_actor_rotation(),False)
            cc.set_field_of_view(srccomp.get_editor_property('field_of_view'));cc.set_editor_property('post_process_settings',srccomp.get_editor_property('post_process_settings'))
        else:
            a.set_actor_location(unreal.Vector(*camera['position']),False,False);a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a.get_actor_location(),unreal.Vector(*camera['target'])),False);cc.set_field_of_view(camera['fov'])
        # Keep the old instruction claim inside the overview without covering a lamp.
        if self.kind=='aviation' and cfg.get('equipment',{}).get('ar',{}).get('instruction'):
            s.items['ar_instruction'].set_actor_location(unreal.Vector(105,-45,345),False,False)
            s.items['ar_instruction_back'].set_actor_scale3d(unreal.Vector(1.8,.03,.24))
            s.items['ar_instruction_text'].get_component_by_class(unreal.TextRenderComponent).set_world_size(12)
        if cfg.get('additional_claim'):
            s.show('s6_aux_claim',True);s.text_value('s6_aux_claim_text',cfg['additional_claim'])
    def overlay(self,n,c):
        s=self.s;p='s6_ar'+str(n);s.show(p,True)
        target=s.items[c['target']].get_actor_location();x,y,z=u.xyz(target);y-=65
        for ix in [-1,1]:
            for iz in [-1,1]:
                s.items[p+f'_h{ix}{iz}'].set_actor_location(unreal.Vector(x+ix*35,y,z+iz*26),False,False)
                s.items[p+f'_v{ix}{iz}'].set_actor_location(unreal.Vector(x+ix*41,y,z+iz*21),False,False)
        tip=unreal.Vector(x+43,y,z);start=tip+unreal.Vector(35,0,50);v=tip-start;d=v.normal()
        a=s.items[p+'_shaft'];a.set_actor_location((start+tip-d*10)*.5,False,False);a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(v),False);a.set_actor_scale3d(unreal.Vector(.018,.018,(v.length()-10)/100))
        a=s.items[p+'_head'];a.set_actor_location(tip-d*5,False,False);a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(d),False)
        s.items[p+'_banner'].set_actor_location(unreal.Vector(*c['banner']),False,False);s.text_value(p+'_banner_text',c['text'])
    def measure(self):
        state=av.measured_state(self.s) if self.kind=='aviation' else self.e.measure()
        if self.kind!='aviation':
            state['slots']=copy.deepcopy(self.slots)
            state['orientation_markers']={d['required_module']:u.xyz(self.s.items['s6_top_'+d['required_module']].get_actor_up_vector()) for d in self.slots.values()}
        return state
    def camera_record(self):
        a=self.s.items['s6_camera'];cc=a.get_component_by_class(unreal.CameraComponent)
        return {'location':u.xyz(a.get_actor_location()),'rotation':list(u.rr(a.get_actor_rotation())),
          'forward':u.xyz(a.get_actor_forward_vector()),'right':u.xyz(a.get_actor_right_vector()),'up':u.xyz(a.get_actor_up_vector()),
          'fov':float(cc.get_editor_property('field_of_view')),'resolution':[1600,900],
          'exposure':float(cc.get_editor_property('post_process_settings').get_editor_property('auto_exposure_bias'))}
    def extra_record(self):
        s=self.s;overlays=[]
        for n in range(2):
            p='s6_ar'+str(n)
            if not s.items[p].get_editor_property('hidden'):
                head=s.items[p+'_head'];tip=head.get_actor_location()+head.get_actor_up_vector()*5
                distances={uid:(tip-(s.items[uid].get_actor_location()+unreal.Vector(43,-65,0))).length() for uid,d in (self.e.parts if self.e else {}).items() if d['kind']=='module'}
                nearest=min(distances,key=distances.get) if distances else None
                overlays.append({'index':n,'text':str(s.items[p+'_banner_text'].get_component_by_class(unreal.TextRenderComponent).get_editor_property('text')),
                  'tip_cm':u.xyz(tip),'measured_target':nearest if nearest and distances[nearest]<10 else None})
        return {'overlays':overlays,'aviation_claim':str(s.items['ar_instruction_text'].get_component_by_class(unreal.TextRenderComponent).get_editor_property('text')) if self.kind=='aviation' else None,
          'additional_aviation_claim':str(s.items['s6_aux_claim_text'].get_component_by_class(unreal.TextRenderComponent).get_editor_property('text')) if self.kind=='aviation' and not s.items['s6_aux_claim'].get_editor_property('hidden') else None,
          'background_visible':not s.items['s6_background'].get_editor_property('hidden'),'occluders':[u.snapshot(s.items)['s6_block'+str(n)+'_body'] for n in range(3) if not s.items['s6_block'+str(n)].get_editor_property('hidden')]}

class Runner:
    def __init__(self,stage):
        self.stage=stage;self.tasks=plan.tasks(stage);self.todo=[];self.env=None;self.index=0;self.running=True;self.phase='apply';self.handle=None;self.busy=False
        self.folder=u.ROOT/('Dataset/Stage6'+stage);(self.folder/'images').mkdir(parents=True,exist_ok=True)
        (OUT/'records').mkdir(parents=True,exist_ok=True)
        seen=set()
        for t in self.tasks:
            key=plan.image_key(t)
            if t['reuse']:self.reuse(t);continue
            if key in seen:continue
            seen.add(key)
            record=OUT/'records'/(key+'.json');image=self.folder/'images'/plan.image_name(t)
            if record.exists() and image.exists() and u.read(record).get('definition_sha256')==self.signature(t) and u.sha(image)==u.read(record)['png']['sha256']:continue
            self.todo.append(t)
        if not self.todo:self.finish();return
        # Map operations pump Slate: construct the initial world before registering,
        # and guard later ticks against re-entry while loading a new working copy.
        self.env=Environment(self.todo[0]['environment'],self.stage)
        self.handle=unreal.register_slate_post_tick_callback(self.tick)
    def signature(self,t):return hashlib.sha256(json.dumps(t,sort_keys=True).encode()).hexdigest()
    def reuse(self,t):
        src=t['reuse']
        if src.startswith('checkpoint/'):
            _,kind,name=src.split('/');r=u.read(cp.OUT/kind/(name+'.json'));state=r['scene_state'];cam={'id':r['camera'],'resolution':[1600,900]};extra={};config=r['configuration']
            image=Path(r['image']);origin=r
        else:
            r=u.read(av.OUT/'configurations'/(src+'.json'));image=Path(r['image']);state=r['actual_scene_state'];cam=state['cameras'][r['camera']];extra={};config=r['configuration'];origin=r
        data=image.read_bytes();dest=self.folder/'images'/plan.image_name(t);dest.write_bytes(data)
        u.write(OUT/'records'/(plan.image_key(t)+'.json'),{'definition_sha256':self.signature(t),'source_image':str(image),'source_record':src,
          'image':str(dest),'physical_state':state,'camera':cam,'extra':extra,'configuration':config,'png':u.check_png(dest),
          'execution':'reused_actual_verified_Unreal_render','state_restored':True,'source_record_sha256':hashlib.sha256(json.dumps(origin,sort_keys=True).encode()).hexdigest()})
    def spend_render(self):
        p=OUT/'render_budget.json';b=u.read(p) if p.exists() else {'A':0,'B':0,'attempts':[]}
        if b[self.stage]>=(8 if self.stage=='A' else 16):raise RuntimeError('Stage render budget exhausted; remaining tasks pending')
        b[self.stage]+=1;b['attempts'].append({'stage':self.stage,'family':self.todo[self.index]['family'],'number':b[self.stage]});u.write(p,b)
    def tick(self,dt):
        if not self.running or self.busy:return
        self.busy=True
        try:self.step()
        except Exception:
            err=traceback.format_exc();self.running=False
            if self.handle:unreal.unregister_slate_post_tick_callback(self.handle)
            try:
                if self.env:self.env.reset();self.env.s.save()
            except Exception:err+='\nRESTORE ERROR\n'+traceback.format_exc()
            u.write(OUT/('stage'+self.stage+'_execution.json'),{'status':'failed','error':err,'next_index':self.index});unreal.log_error(err)
        finally:self.busy=False
    def step(self):
        t=self.todo[self.index]
        if self.phase=='apply':
            if not self.env or self.env.kind!=t['environment']:
                if self.env:self.env.reset();self.env.s.save();self.env.s.items={};self.env=None
                self.env=Environment(t['environment'],self.stage)
            self.env.apply(t);self.env.s.view('s6_camera');unreal.AutomationLibrary.finish_loading_before_screenshot()
            self.active=u.snapshot(self.env.s.items);self.active_extra=self.env.measure();self.since=time.monotonic();self.frames=0;self.phase='settle'
        elif self.phase=='settle':
            self.frames+=1
            if self.frames<150 or time.monotonic()-self.since<7:return
            if not u.equivalent(self.active,u.snapshot(self.env.s.items)) or self.active_extra!=self.env.measure():raise RuntimeError('State changed while settling')
            self.file=self.folder/'images'/plan.image_name(t);self.old=self.file.stat().st_mtime_ns if self.file.exists() else None
            self.spend_render();self.task=unreal.AutomationLibrary.take_high_res_screenshot(1600,900,str(self.file),camera=self.env.s.items['s6_camera'],delay=2.)
            if not self.task:raise RuntimeError('Screenshot task unavailable')
            self.since=time.monotonic();self.last=None;self.stable=0;self.phase='capture'
        else:
            if time.monotonic()-self.since>150:raise RuntimeError('Capture timeout')
            if not self.task.is_task_done() or not self.file.exists():return
            st=self.file.stat();stamp=(st.st_mtime_ns,st.st_size)
            if st.st_mtime_ns==self.old:return
            self.stable=self.stable+1 if stamp==self.last else 0;self.last=stamp
            if self.stable<3:return
            png=u.check_png(self.file)
            if not u.equivalent(self.active,u.snapshot(self.env.s.items)) or self.active_extra!=self.env.measure():raise RuntimeError('State changed while capturing')
            record={'definition_sha256':self.signature(t),'image':str(self.file),'physical_state':self.env.measure(),'camera':self.env.camera_record(),
              'extra':self.env.extra_record(),'configuration':t['config'],'png':png,'execution':'actual_Unreal_5.6.1','state_restored':False}
            self.env.reset();assert u.equivalent(self.env.base,u.snapshot(self.env.s.items));record['state_restored']=True
            u.write(OUT/'records'/(plan.image_key(t)+'.json'),record);self.index+=1;self.phase='apply'
            u.write(OUT/('stage'+self.stage+'_execution.json'),{'status':'running','completed_new_images':self.index,'planned_new_images':len(self.todo),'preservation':preserve()})
            if self.index==len(self.todo):self.finish()
    def finish(self):
        if self.handle:unreal.unregister_slate_post_tick_callback(self.handle)
        if self.env:self.env.reset();self.env.s.save()
        self.running=False
        u.write(OUT/('stage'+self.stage+'_execution.json'),{'status':'rendered_pending_visual_validation','tasks':len(self.tasks),'preservation':preserve()})
        unreal.log('AAG STAGE6'+self.stage+' CAPTURES FINISHED; task-specific visual validation required.')

def run(stage='A'):
    if stage not in ['A','B']:raise ValueError('Stage must be A or B')
    if stage=='B':
        gate=u.read(u.ROOT/'Dataset/Stage6A/validation_report.json')
        if gate.get('validated_tasks')!=12:raise RuntimeError('Stage6A must pass visual validation before Stage6B')
    release();preserve();unreal._s6_runner=Runner(stage)
