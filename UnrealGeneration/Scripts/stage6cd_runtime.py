"""Stage6C/D working copies, actual measured capture, shared 40-attempt ceiling."""
import copy,hashlib,json,math,types
from pathlib import Path
import unreal
import stage4_common as u
import stage5_aviation as av
import stage5_spec as spec
import checkpoint_environments as cp
import stage6_runtime as base
import stage6cd_plan as plan
import stage6cd_integrity
OUT=u.ROOT/'Saved/ARAssemblyGuard/Stage6CD'
OWNER='ARAssemblyGuard.Stage6CD.v1'
def preserve():
    return stage6cd_integrity.check(u.ROOT)
if not hasattr(base,'_cd_base_environment'):base._cd_base_environment=next(c for c in base.Environment.__mro__ if c.__module__=='stage6_runtime')
class Environment(base._cd_base_environment):
    def __init__(self,kind,stage):
        self.kind=kind;self.stage=stage;self.slots={};self.e=None
        src=spec.LEVEL if kind=='aviation' else '/Game/ARAssemblyGuard/'+cp.LEVELS[kind]
        level='/Game/ARAssemblyGuard/Stage6'+stage+'/'+kind+'_Working'
        unreal.EditorAssetLibrary.make_directory(level.rsplit('/',1)[0]);self.s=u.Scene(level,OWNER,src);s=self.s
        for key in ['Panel','Rubber','Rim','Dial','Engraving','Needle','AR','Mirror','GlareEmitter']:s.materials[key]=unreal.load_asset('/Game/ARAssemblyGuard/Stage5A/Materials/MI_'+key)
        s.materials['Labels']=unreal.load_asset('/Game/ARAssemblyGuard/Stage5A/Materials/M_Text')
        if kind=='aviation':
            for uid in spec.LAMPS:
                path='/Game/ARAssemblyGuard/Stage6D/Materials/MI_'+uid
                if not s.eal.does_asset_exist(path):
                    m=s.eal.duplicate_asset('/Game/ARAssemblyGuard/Stage5A/Materials/MI_'+uid,path);s.eal.set_metadata_tag(m,'AAGOwner',OWNER);s.eal.save_loaded_asset(m)
                else:
                    m=unreal.load_asset(path)
                    if s.eal.get_metadata_tag(m,'AAGOwner')!=OWNER:raise RuntimeError('Unowned material')
                s.materials[uid]=m;s.items[uid+'_lens'].static_mesh_component.set_material(0,m)
            av.configure(s,spec.BASE)
        else:
            d=u.read(cp.OUT/kind/'inventory.json');self.e=cp.Environment.__new__(cp.Environment)
            self.e.kind=kind;self.e.s=s;self.e.parts=d['parts'];self.e.ports=d['ports'];self.e.lamps=d['lamps'];self.e.cables=d['rules']['required_connections']
            for uid,p in d['parts'].items():
                if p['kind']=='module':
                    rack='R1' if uid[0]=='A' else 'R2';self.slots[rack+'-S'+uid[1:]]={'required_module':uid,'position':p['baseline_position_cm'],'rack':rack}
        self.setup();ids={k:a.get_path_name() for k,a in s.items.items()};s.used=set();self.setup();assert ids=={k:a.get_path_name() for k,a in s.items.items()}
        self.base=u.snapshot(s.items)
        if self.e:self.e.nominal=self.base
        self.default_materials={uid:s.items[uid].static_mesh_component.get_material(0) for uid in s.items if '_seg' in uid and isinstance(s.items[uid],unreal.StaticMeshActor)}
        self.reset();s.save();self.base_extra=self.measure()
        u.write(OUT/(stage+'_'+kind+'_setup.json'),{'source':src,'level':level,'actor_count':len(s.items),'double_setup_same_actor_paths':True,'new_ids':sorted(s.used),'baseline_physical_state':self.base_extra,'preservation':preserve()})
    def setup(self):
        super().setup();s=self.s
        if self.kind!='gear':return
        # Fixed recesses and independent labels remain after pin removal.
        for uid in ['PIN_A','PIN_B']:
            x,y,z=u.xyz(s.items[uid].get_actor_location());av.cylinder(s,'cd_recess_'+uid,(x,-29,z),16,3,'Rubber')
        s.sign('cd_pin_site','PIN_B SITE',(55,-88,307),60,10,5,'Rubber')
        for uid,p in [('HYD_BODY',(-94,-23,235)),('STRUT',(25,-25,245)),('TOP_BRACKET',(0,-42,328))]:
            s.sign('cd_label_'+uid,uid,p,60,10,5,'Rubber',parent=uid)
        for uid in ['TOP_F-50','TOP_F50']:
            x,y,z=u.xyz(s.items[uid].get_actor_location());s.text('cd_label_'+uid,uid,(x,-44,z+14),4)
        s.mesh('cd_top_triangle',(0,-42,351),(9,3,10),'Engraving','Cone',parent='TOP_BRACKET')
        # Wheel-face labels face the outward X direction; fixed to the wheel, not the bolts.
        for uid,x,sgn in [('WHEEL_L',114,1),('WHEEL_R',-114,-1)]:
            for n,y,z in [(1,32,65),(2,0,98),(3,-33,65),(4,0,31)]:
                s.mesh('cd_'+uid+'_plate'+str(n),(x,y,z),(2,16,8),'Rubber',parent=uid)
                a=s.text('cd_'+uid+'_label'+str(n),'F'+str(n),(x+sgn*1.3,y,z),5,parent=uid);a.set_actor_rotation(unreal.Rotator(yaw=0 if sgn>0 else 180),False)
            a=s.text('cd_'+uid+'_title',uid,(x+sgn*1.4,0,116),6,parent=uid);a.set_actor_rotation(unreal.Rotator(yaw=0 if sgn>0 else 180),False)
        # Fixed ruler and a movable center witness tied to HYD_BODY.
        s.mesh('cd_ruler_back',(-65,-23,190),(78,3,10),'Rubber')
        for n in range(-3,4):
            x=-65+n*10;s.mesh('cd_tick'+str(n),(x,-26,192),(1,1,6),'Engraving');s.text('cd_ticklabel'+str(n),str(n*10),(x,-27,182),3.3)
        s.mesh('cd_zero',(-65,-27,210),(1,1,28),'Yellow')
        s.sign('cd_alignment_id','HYD CENTER / cm',(-65,-25,167),90,10,5,'Rubber')
        s.mesh('cd_hyd_witness',(-65,-35,210),(6,2,6),'Orange','Sphere',parent='HYD_BODY')
        # A spare wheel and loose pins belong to the background group only.
        s.mesh('cd_spare_wheel',(215,90,60),(90,90,25),'Rubber','Cylinder',r=(90,0,0),parent='s6_background')
        for n in range(3):av.cylinder(s,'cd_spare_pin'+str(n),(220+n*12,-20,92),6,15,'Rim','s6_background')
    def overlay(self,n,c):
        if self.kind!='gear':return super().overlay(n,c)
        s=self.s;p='s6_ar'+str(n);s.show(p,True);x,y,z=u.xyz(s.items[c['target']].get_actor_location());y-=45
        hx,hz=c.get('span',[25,20])
        for ix in [-1,1]:
            for iz in [-1,1]:
                s.items[p+f'_h{ix}{iz}'].set_actor_location(unreal.Vector(x+ix*(hx-6),y,z+iz*hz),False,False)
                s.items[p+f'_v{ix}{iz}'].set_actor_location(unreal.Vector(x+ix*hx,y,z+iz*(hz-5)),False,False)
        tip=unreal.Vector(x+hx+3,y,z);start=tip+unreal.Vector(15,0,25);v=tip-start;d=v.normal()
        a=s.items[p+'_shaft'];a.set_actor_location((start+tip-d*10)*.5,False,False);a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(v),False);a.set_actor_scale3d(unreal.Vector(.012,.012,(v.length()-10)/100))
        a=s.items[p+'_head'];a.set_actor_location(tip-d*5,False,False);a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(d),False)
        s.items[p+'_banner'].set_actor_location(unreal.Vector(*c['banner']),False,False);s.text_value(p+'_banner_text',c['text']);s.items[p+'_banner_back'].set_actor_scale3d(unreal.Vector(c.get('width',150)/100,.03,.16))
        s.items[p+'_banner_text'].get_component_by_class(unreal.TextRenderComponent).set_world_size(c.get('font',7))
    def apply(self,t):
        super().apply(t);self.current=copy.deepcopy(t)
    def measure(self):
        r=super().measure()
        if self.kind=='gear':
            r['alignment']={'component':'HYD_BODY','center_marker_cm':u.xyz(self.s.items['cd_hyd_witness'].get_actor_location()),'reference_cm':u.xyz(self.s.items['cd_zero'].get_actor_location()),'tolerance_cm':5}
            r['orientation']={'TOP_BRACKET':u.xyz(self.s.items['cd_top_triangle'].get_actor_up_vector())}
        lights={}
        if self.kind!='aviation':
            for uid in ['key','fill']:lights[uid]={'lumens':self.s.items[uid].get_component_by_class(unreal.RectLightComponent).get_editor_property('intensity'),'location':u.xyz(self.s.items[uid].get_actor_location())}
        r['scene_lighting']=lights
        return r
    def extra_record(self):
        if self.kind!='gear':return super().extra_record()
        s=self.s;overlays=[]
        for n,c in enumerate(self.current['config'].get('ar',[])):
            p='s6_ar'+str(n);head=s.items[p+'_head'];tip=head.get_actor_location()+head.get_actor_up_vector()*5;hx=c.get('span',[25,20])[0]
            anchor=tip-unreal.Vector(hx+3,-45,0);distances={uid:(anchor-a.get_actor_location()).length() for uid,a in s.items.items() if uid in self.e.parts};nearest=min(distances,key=distances.get)
            overlays.append({'text':str(s.items[p+'_banner_text'].get_component_by_class(unreal.TextRenderComponent).get_editor_property('text')),'tip_cm':u.xyz(tip),'measured_target':nearest if distances[nearest]<.01 else None,'reconstructed_target_cm':u.xyz(anchor)})
        return {'overlays':overlays,'background_visible':not s.items['s6_background'].get_editor_property('hidden'),'occluders':[u.snapshot(s.items)['s6_block'+str(n)+'_body'] for n in range(3) if not s.items['s6_block'+str(n)].get_editor_property('hidden')],'timestamp_ms':self.current.get('timestamp_ms')}
class Runner(base.Runner):
    def reuse(self,t):
        if not t['reuse'].startswith('stage6/'):return super().reuse(t)
        _,stage,key=t['reuse'].split('/');source=OUT.parent/'Stage6/records'/(key+'.json');r=u.read(source);src=Path(r['image']);dest=self.folder/'images'/plan.image_name(t);dest.write_bytes(src.read_bytes())
        r.update(definition_sha256=self.signature(t),source_image=str(src),source_record=str(source),image=str(dest),execution='reused_actual_verified_Unreal_render',png=u.check_png(dest));u.write(OUT/'records'/(t['family']+'.json'),r)
    def spend_render(self):
        p=OUT/'render_budget.json';b=u.read(p) if p.exists() else {'C':0,'D':0,'attempts':[]}
        if b['C']+b['D']>=40:raise RuntimeError('Combined 40-render ceiling reached; checkpoint pending tasks')
        b[self.stage]+=1;b['attempts'].append({'stage':self.stage,'frame':self.todo[self.index]['family'],'attempt':len(b['attempts'])+1});u.write(p,b)
    def step(self):
        old=self.index;super().step()
        if self.index!=old and self.env:
            assert self.env.measure()==self.env.base_extra,'Instrument/material/lighting reset mismatch'
            f=self.todo[old];p=OUT/'records'/(f['family']+'.json');r=u.read(p);r['timestamp_ms']=f.get('timestamp_ms');r['equipment_and_lighting_restore_verified']=True;u.write(p,r)
            u.write(OUT/('restore_'+self.stage+'.json'),{'actor_transform_visibility_text':True,'measured_equipment_lighting_material_states':True,'completed':self.index})
    def finish(self):
        if self.env:assert self.env.measure()==self.env.base_extra
        super().finish()
def run(stage):
    if stage not in ['C','D']:raise ValueError(stage)
    if stage=='C':
        gate=u.read(u.ROOT/'Saved/ARAssemblyGuard/Stage6/CONSOLIDATED_STAGE6AB_REPORT.json');assert gate['cumulative_validated']==56
    else:assert u.read(u.ROOT/'Dataset/Stage6C/validation_report.json')['validated_tasks']==12
    base.release();preserve()
    # Reuse the proven asynchronous capture engine with a separate plan and output root.
    base.OUT=OUT;base.plan=plan;base.Environment=Environment;base.preserve=preserve
    unreal._s6_runner=Runner(stage)
