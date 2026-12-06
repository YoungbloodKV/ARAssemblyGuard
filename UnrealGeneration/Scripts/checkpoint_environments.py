"""Shared modular Stage5B/C/D builders, state controller and six C/D captures.
Earlier generators/assets are read-only. No benchmark questions or evaluator.
"""
import copy,importlib,math,sys
from pathlib import Path
import unreal
import stage4_common as u
import stage5_aviation as shapes
OUT=u.ROOT/'Saved/ARAssemblyGuard/Checkpoint'
OWNER='ARAssemblyGuard.Checkpoint.v1'
LEVELS={'portable':'Stage5B/Prototype_Portable_Test_Panel','industrial':'Stage5B/Prototype_Industrial_Cabinet_Complex',
 'avionics':'Stage5C/Prototype_Aviation_Avionics','gear':'Stage5D/Prototype_Aviation_LandingGear'}
def preserve():
    before=u.read(OUT/'protected_before.json');changed=[p for p,h in before.items() if not (u.ROOT/p).exists() or u.sha(u.ROOT/p)!=h]
    if changed:raise RuntimeError('Prior files changed: '+str(changed))
    return {'files_checked':len(before),'unchanged':True}
def point(a):return u.xyz(a.get_actor_location())
def distance(a,b):return (unreal.Vector(*a)-unreal.Vector(*b)).length()
def light_at_time(mode,t_ms,period_ms=1000,duty=.5):
    if mode=='off':return False
    if mode=='steady':return True
    if mode!='flash' or period_ms<=0 or not 0<duty<1:raise ValueError('Invalid temporal lamp specification')
    return t_ms%period_ms<period_ms*duty

class Environment:
    def __init__(self,kind):
        self.kind=kind;self.s=u.Scene('/Game/ARAssemblyGuard/'+LEVELS[kind],OWNER)
        self.parts={};self.ports={};self.cables={};self.lamps={};self.nominal=None
        for key in ['Panel','Rubber','Rim','Dial','Engraving','Needle','AR']:
            self.s.materials[key]=unreal.load_asset('/Game/ARAssemblyGuard/Stage5A/Materials/MI_'+key)
        self.s.materials['Labels']=unreal.load_asset('/Game/ARAssemblyGuard/Stage5A/Materials/M_Text')
    def root(self,uid,p,kind,parent=None):
        self.s.group(uid,p,parent);self.parts[uid]={'kind':kind,'baseline_position_cm':list(p)}
    def label(self,uid,value,p,size=8,parent=None):self.s.text(uid,value,p,size,parent=parent)
    def bar(self,uid,a,b,diam=4,mat='Rim',parent=None):return shapes.line(self.s,uid,a,b,diam,mat,parent)
    def disc(self,uid,p,diam=10,depth=4,mat='Rim',parent=None):return shapes.cylinder(self.s,uid,p,diam,depth,mat,parent)
    def bolt(self,uid,p,parent=None):
        x,y,z=p;self.disc(uid+'_mount',p,7,2,'Rubber',parent)
        self.root(uid,(x,y-2,z),'fastener',parent);self.disc(uid+'_head',(x,y-3,z),5,3,'Rim',uid)
        self.s.mesh(uid+'_slot',(x,y-5,z),(3,1,.8),'Rubber',parent=uid)
    def port(self,uid,p,parent=None):
        self.root(uid,p,'socket',parent);self.ports[uid]={'parent':parent}
        self.disc(uid+'_rim',p,10,5,'Rim',uid);x,y,z=p
        self.disc(uid+'_hole',(x,y-3,z),6,2,'Rubber',uid)
        self.s.mesh(uid+'_key',(x+3,y-5,z+3),(2,2,3),'Orange',parent=uid)
        self.label(uid+'_id',uid,(x,y-7,z-10),4.8,uid)
    def lamp(self,uid,p,parent):
        self.root(uid,p,'indicator',parent);self.lamps[uid]=True
        self.disc(uid+'_housing',p,8,4,'Rim',uid);x,y,z=p
        self.s.mesh(uid+'_off',(x,y-3,z),(5,3,5),'Rubber','Sphere',parent=uid)
        self.s.mesh(uid+'_on',(x,y-3,z),(5,3,5),'Green','Sphere',parent=uid)
        self.s.show(uid+'_off',False)
    def module(self,uid,p):
        x,y,z=p;self.root(uid,p,'module')
        self.s.mesh(uid+'_case',p,(76,54,43),'Panel',parent=uid)
        self.s.mesh(uid+'_face',(x,y-29,z),(74,4,41),'Rim',parent=uid)
        self.s.mesh(uid+'_labelback',(x,y-32,z+10),(54,2,10),'Rubber',parent=uid)
        self.label(uid+'_id',uid,(x,y-34,z+10),7,uid)
        for dx in (-22,22):self.port(uid+('_J1' if dx>0 else '_J2'),(x+dx,y-35,z-5),uid)
        self.lamp(uid+'_L',(x-30,y-35,z+13),uid)
        for n,dx in enumerate((-33,33)):self.bolt(uid+'_F'+str(n+1),(x+dx,y-33,z-17),uid)
        for dx in (-30,30):self.bar(uid+'_handle'+str(dx),(x+dx,y-40,z+3),(x+dx,y-40,z-8),2,'Rubber',uid)
    def cable(self,uid,source,destination,index=0,mat='Orange'):
        self.root(uid,(0,0,0),'harness');self.cables[uid]={'source':source,'destination':destination,'lane':index,'material':mat}
        for end in ['source','destination']:
            self.root(uid+'_'+end,(0,0,0),'plug',uid)
            self.disc(uid+'_'+end+'_body',(0,0,0),7,10,'Rubber',uid+'_'+end)
            self.disc(uid+'_'+end+'_ring',(0,-6,0),8,2,'Rim',uid+'_'+end)
            self.s.mesh(uid+'_'+end+'_key',(2,-7,2),(2,2,3),'Orange',parent=uid+'_'+end)
        for n in range(5):self.bar(uid+'_seg'+str(n),(0,0,n),(0,0,n+1),2.1,mat,uid)
        self.label(uid+'_id',uid,(0,-110,150),5,uid)
        self.route(uid,{})
    def route(self,uid,cfg):
        c=self.cables[uid];ends={}
        for end in ['source','destination']:
            port=cfg.get(end,c[end]);p=point(self.s.items[port]);p[1]-=8
            if not cfg.get(end+'_connected',True):p[0]+=20;p[1]-=24;p[2]-=16
            self.s.items[uid+'_'+end].set_actor_location(unreal.Vector(*p),False,False);ends[end]=p
        a,b=ends['source'],ends['destination'];lane=c['lane']
        midy=min(a[1],b[1])-22-lane%3*5
        midx=(a[0]+b[0])/2+(lane%4-1.5)*12
        points=[a,[a[0],midy,a[2]-12],[midx,midy,a[2]-24],[midx,midy,b[2]-24],[b[0],midy,b[2]-12],b]
        for n,(start,end) in enumerate(zip(points,points[1:])):
            v=unreal.Vector(*end)-unreal.Vector(*start);act=self.s.items[uid+'_seg'+str(n)]
            act.set_actor_location((unreal.Vector(*end)+unreal.Vector(*start))*.5,False,False)
            act.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(v),False);act.set_actor_scale3d(unreal.Vector(.021,.021,max(v.length(),.1)/100))
        self.s.items[uid+'_id'].set_actor_location(unreal.Vector(midx,midy-3,(a[2]+b[2])/2-24),False,False)
    def surroundings(self,title):
        s=self.s;s.mesh('floor',(0,0,-14),(1800,1600,24),'Concrete');s.mesh('wall',(0,280,260),(1200,20,580),'Wall')
        s.sign('notice',title+' / FICTIONAL TRAINING FIXTURE',(0,240,420),800,30,15,'Rubber')
        s.light('key',(100,-450,600),(0,0,160),65000,350);s.light('fill',(-400,-250,400),(0,0,160),30000,250)
        s.group('occluder');s.mesh('occluder_body',(0,-130,200),(80,8,95),'Panel',parent='occluder');s.show('occluder',False)
        s.group('distraction');s.mesh('distraction_case',(-340,-30,40),(65,60,80),'Orange',parent='distraction');s.show('distraction',False)
        s.group('ar_marker');s.mesh('ar_pointer',(0,0,0),(7,7,16),'AR','Cone',parent='ar_marker')
        s.sign('ar_text','INSPECT TARGET',(0,-70,375),380,30,13,'Rubber',(100,240,255));s.show('ar_marker',False);s.show('ar_text',False)
    def racks(self):
        s=self.s;kind=self.kind
        centers=[0] if kind!='avionics' else [130,-130]
        rows=2 if kind=='portable' else (4 if kind=='avionics' else 5)
        width=200;top=rows*60+80
        for j,x in enumerate(centers):
            rid='R'+str(j+1);s.group(rid,(x,0,0));s.mesh(rid+'_back',(x,45,top/2),(width,8,top),'Panel',parent=rid)
            for dx in (-100,100):s.mesh(rid+'_post'+str(dx),(x+dx,0,top/2),(7,100,top),'Rim',parent=rid)
            for z in (8,top):s.mesh(rid+'_frame'+str(z),(x,0,z),(207,100,8),'Rim',parent=rid)
            for row in range(rows):
                z=60+60*row;s.mesh(rid+'_rail'+str(row),(x,-2,z-25),(196,70,5),'Rim',parent=rid)
                for col in range(2):self.module(('A' if j==0 else 'B')+str(row*2+col+1).zfill(2),(x+45-col*90,0,z))
            s.sign(rid+'_id',('FIELD TEST CASE' if kind=='portable' else 'RACK '+rid),(x,-56,top-10),180,16,9,'Rubber')
        mods=[k for k,p in self.parts.items() if p['kind']=='module']
        count=2 if kind=='portable' else (12 if kind=='avionics' else 8)
        for i in range(count):
            src=mods[i%len(mods)]+'_J1';dst=mods[(i+len(mods)//2+1)%len(mods)]+'_J2'
            self.cable('H'+str(i+1).zfill(2),src,dst,i,['Orange','Blue','Black'][i%3])
        if kind=='portable':
            for x in (-50,50):self.bar('handle_support'+str(x),(x,0,top),(x,0,top+24),7,'Rubber')
            self.bar('carry_handle',(-50,0,top+24),(50,0,top+24),8,'Rubber')
            s.mesh('bench',(0,40,-1),(320,190,10),'Paint')
        s.camera('Camera_front',(0,-900,300),(0,0,top/2),46)
        s.camera('Camera_angle',(430,-820,400),(0,0,top/2),48)
        s.camera('Camera_detail',(180,-470,245),(100 if kind=='avionics' else 0,-20,180),48)
    def gear(self):
        s=self.s
        self.root('STRUT',(0,0,235),'strut');self.bar('strut_outer',(0,0,130),(0,0,340),24,'Rim','STRUT')
        self.root('PISTON',(0,0,105),'piston');self.bar('piston_body',(0,0,75),(0,0,170),14,'White','PISTON')
        self.root('AXLE',(0,0,65),'axle');self.bar('axle_body',(-95,0,65),(95,0,65),14,'Rim','AXLE')
        for uid,x in [('WHEEL_L',85),('WHEEL_R',-85)]:
            self.root(uid,(x,0,65),'wheel')
            for name,diam,depth,mat,dx in [('tire',125,38,'Rubber',0),('rim',75,40,'Rim',0),('hub',28,46,'Panel',0)]:
                a=s.mesh(uid+'_'+name,(x+dx,0,65),(diam,diam,depth),mat,'Cylinder',parent=uid)
                a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(unreal.Vector(1,0,0)),False)
            # Fasteners sit on the outward wheel face, with their axes along X.
            for n in range(4):
                th=n*math.pi/2;sgn=1 if x>0 else -1;bid=uid+'_F'+str(n+1)
                p=(x+sgn*22,17*math.cos(th),65+17*math.sin(th));self.bolt(bid,p,uid)
                s.items[bid].set_actor_location(unreal.Vector(p[0]+sgn*2,p[1],p[2]),False,False)
                for aid in [bid,bid+'_mount']:s.items[aid].set_actor_rotation(unreal.Rotator(yaw=90*sgn),False)
        self.root('TOP_BRACKET',(0,0,340),'bracket');s.mesh('top_mount',(0,0,340),(130,70,15),'Panel',parent='TOP_BRACKET')
        for x in (-50,50):self.bolt('TOP_F'+str(x),(x,-38,340),'TOP_BRACKET')
        for uid,a,b in [('LINK_A',(0,-28,120),(90,-28,210)),('LINK_B',(90,-28,210),(0,-28,285)),
                        ('HYD_BODY',(-65,15,150),(-65,15,280)),('HYD_ROD',(-65,15,95),(-65,15,170))]:
            self.root(uid,a,'linkage' if uid.startswith('LINK') else 'hydraulic')
            self.bar(uid+'_body',a,b,9 if uid.startswith('LINK') or uid=='HYD_ROD' else 13,'Rim' if uid!='HYD_ROD' else 'White',uid)
        for uid,p in [('PIN_A',(90,-33,210)),('PIN_B',(0,-33,285))]:
            self.root(uid,p,'locking_pin');self.disc(uid+'_pin',p,12,22,'Orange',uid)
            self.bar(uid+'_flag',(p[0],-48,p[2]),(p[0]+20,-48,p[2]),3,'Red',uid)
            self.label(uid+'_id',uid,(p[0]+24,-52,p[2]),7)
        for uid,p in [('S_TOP',(-65,-12,280)),('S_LOWER',(-65,-12,100)),('S_RETURN',(-40,-12,100)),('S_AXLE',(25,-15,75)),('S_ALT',(55,-15,75))]:self.port(uid,p)
        s.mesh('hydraulic_lower_manifold',(-52,5,100),(45,30,15),'Panel')
        self.bar('hydraulic_mount_top',(-65,15,270),(0,15,270),8,'Panel')
        self.cable('HOSE_1','S_TOP','S_LOWER',1,'Black');self.cable('HOSE_2','S_RETURN','S_AXLE',2,'Blue')
        for z in (100,200,300):
            s.mesh('alignment_'+str(z),(0,-20,z),(45,1,1.3),'Yellow')
            self.label('alignment_id_'+str(z),'REF '+str(z),(45,-26,z),6)
        s.mesh('base',(0,0,-4),(300,180,6),'Backplate')
        s.sign('assembly_id','LG-X / SYNTHETIC MECHANICAL ASSEMBLY',(0,15,380),360,23,10,'Rubber')
        s.camera('Camera_front',(330,-900,320),(0,0,185),48)
        s.camera('Camera_angle',(-380,-850,330),(0,0,190),48)
        s.camera('Camera_detail',(180,-420,270),(0,-10,210),44)
    def build(self):
        self.s.used=set();self.parts={};self.ports={};self.cables={};self.lamps={}
        self.surroundings('AVIONICS BAY' if self.kind=='avionics' else self.kind.upper())
        self.gear() if self.kind=='gear' else self.racks()
        self.s.save();self.nominal=u.snapshot(self.s.items)
    def reset(self):
        u.restore(self.s.items,self.nominal)
        for uid,v in [('key',65000),('fill',30000)]:self.s.items[uid].get_component_by_class(unreal.RectLightComponent).set_intensity(v)
    def apply(self,cfg):
        self.reset();s=self.s
        for uid,change in cfg.get('parts',{}).items():
            if uid not in self.parts:raise ValueError('Unknown controllable part '+uid)
            if 'offset' in change:s.items[uid].set_actor_location(unreal.Vector(*self.nominal[uid]['location'])+unreal.Vector(*change['offset']),False,False)
            if 'rotation' in change:s.items[uid].set_actor_rotation(unreal.Rotator(pitch=change['rotation'][0],yaw=change['rotation'][1],roll=change['rotation'][2]),False)
        for uid in self.cables:self.route(uid,cfg.get('connections',{}).get(uid,{}))
        for uid,on in cfg.get('indicators',{}).items():s.show(uid+'_on',on);s.show(uid+'_off',not on)
        for uid,mode in cfg.get('temporal_indicators',{}).items():
            on=light_at_time(mode,cfg.get('timestamp_ms',0));s.show(uid+'_on',on);s.show(uid+'_off',not on)
        # Presence wins over a requested lamp state on an absent parent module.
        for uid,change in cfg.get('parts',{}).items():
            if 'present' in change:s.show(uid,change['present'])
        if cfg.get('lighting')=='shadow':
            s.items['fill'].get_component_by_class(unreal.RectLightComponent).set_intensity(1000)
            a=s.items['key'];a.set_actor_location(unreal.Vector(-400,-180,450),False,False)
            a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a.get_actor_location(),unreal.Vector(0,0,180)),False)
        if cfg.get('lighting')=='low':
            for uid in ['key','fill']:s.items[uid].get_component_by_class(unreal.RectLightComponent).set_intensity(900)
        s.show('occluder',cfg.get('occlusion',False));s.show('distraction',cfg.get('distraction',False))
        if cfg.get('ar_target'):
            uid=cfg['ar_target'];p=s.items[uid].get_actor_location()+unreal.Vector(0,-35,35)
            a=s.items['ar_pointer'];a.set_actor_location(p,False,False);a.set_actor_rotation(unreal.Rotator(pitch=180),False)
            s.show('ar_marker',True);s.show('ar_text',True);s.text_value('ar_text_text',cfg.get('instruction','INSPECT '+uid))
    def measure(self):
        s=self.s;parts={}
        for uid,d in self.parts.items():
            a=s.items[uid];parts[uid]={'kind':d['kind'],'present':not a.get_editor_property('hidden'),'position_cm':point(a),
              'rotation_degrees':list(u.rr(a.get_actor_rotation())),'offset_cm':distance(point(a),self.nominal[uid]['location'])}
        graph={}
        for uid,c in self.cables.items():
            graph[uid]={}
            for end in ['source','destination']:
                p=point(s.items[uid+'_'+end]);dist={port:distance(p,[*point(s.items[port])[:1],point(s.items[port])[1]-8,point(s.items[port])[2]]) for port in self.ports}
                closest=min(dist,key=dist.get);graph[uid][end]={'nearest_port':closest,'distance_cm':dist[closest],
                  'connected':dist[closest]<=3 and parts[closest]['present'] and parts[uid+'_'+end]['present'],
                  'specified_port':c[end],'correct_endpoint':closest==c[end] and dist[closest]<=3 and parts[closest]['present'] and parts[uid+'_'+end]['present']}
        return {'parts':parts,'connection_graph':graph,'indicators':{uid:not s.items[uid+'_on'].get_editor_property('hidden') for uid in self.lamps}}
    def rules(self):
        return {'notice':'Fictional assembly, not certified aviation equipment or actual maintenance instructions.',
          'required_parts':list(self.parts),'nominal_transforms':{uid:self.nominal[uid] for uid in self.parts},
          'position_tolerance_cm':3.,'orientation_tolerance_degrees':5.,'connector_mating_tolerance_cm':3.,
          'required_connections':self.cables,'potential_impact_policy':{'missing_fastener':'synthetic_retention_concern','missing_locking_pin':'synthetic_locking_concern',
            'wrong_endpoint':'synthetic_routing_concern','module_offset':'synthetic_fit_concern','unknown_visibility':'manual_review'},
          'rules':'Each required part is present at its nominal transform; each named cable end mates with its specified port. Multiple violations are independent; a shadow is not absence.'}
    def test_controls(self):
        uid=next(iter(self.parts));other=next(iter(self.cables));ports=list(self.ports)
        cfg={'parts':{uid:{'present':False,'offset':[10,0,0],'rotation':[0,15,0]}},'connections':{other:{'destination':ports[-1],'destination_connected':False}}}
        self.apply(cfg);r=self.measure();assert not r['parts'][uid]['present'];assert r['parts'][uid]['offset_cm']>9
        assert not r['connection_graph'][other]['destination']['connected'];self.reset()
        assert u.equivalent(self.nominal,u.snapshot(self.s.items))
        assert [light_at_time('flash',n) for n in [0,250,500,750,1000]]==[True,True,False,False,True]
        return {'transform_visibility_connection_restore':'passed','temporal_state_function':'passed_not_rendered'}

class Capture(u.Captures):
    def __init__(self,env,*args,**kwargs):self.env=env;super().__init__(env.s,*args,**kwargs)
    def step(self):
        old=self.index;super().step()
        if self.index!=old and self.running:self.env.reset()

class Factory:
    def __init__(self,kinds):self.kinds=kinds;self.index=0;self.env=None;self.running=True;self.start()
    def start(self):
        if self.env:self.env.s.items={};self.env=None
        old=getattr(unreal,'_aag4_capture',None)
        if old:old.scene=None;old.task=None
        e=Environment(self.kinds[self.index]);self.env=e;unreal._checkpoint_scene=e.s
        try:
            e.build();ids={k:a.get_path_name() for k,a in e.s.items.items()};e.build()
            assert ids=={k:a.get_path_name() for k,a in e.s.items.items()};checks=e.test_controls();e.s.save()
        except Exception:e.s.ls.save_current_level();self.running=False;raise
        folder=OUT/e.kind
        u.write(folder/'inventory.json',{'level':e.s.level,'actor_count':len(e.s.items),'parts':e.parts,'ports':e.ports,'lamps':e.lamps,
         'cameras':['Camera_front','Camera_angle','Camera_detail'],'rules':e.rules(),'controls':['parts.present','parts.offset','parts.rotation','connections.source/destination',
         'connections.source_connected/destination_connected','indicators','temporal_indicators','timestamp_ms','lighting','occlusion','distraction','ar_target','instruction','seed'],
         'double_build_same_actor_paths':True,'checks':checks,'preservation':preserve()})
        jobs=[]
        if e.kind in ['portable','industrial']:specs=[('overview','Camera_front',{})]
        else:specs=[('front','Camera_front',{}),('angle','Camera_angle',{'lighting':'shadow'}),('detail','Camera_detail',{})]
        for name,cam,cfg in specs:
            cfg.update(seed=55301+self.index,timestamp_ms=0)
            jobs.append({'file':name+'.png','camera':cam,'apply':lambda cfg=cfg:e.apply(cfg),
              'record':lambda png,name=name,cam=cam,cfg=cfg:u.write(folder/(name+'.json'),{'image':str(folder/'images'/(name+'.png')),'camera':cam,'configuration':cfg,'scene_state':e.measure(),'png':png,'purpose':'environment_verification_only'})})
        Capture(e,jobs,folder/'images',on_finish=self.finished)
    def finished(self,cap):
        self.env.reset();self.env.s.save();u.write(OUT/self.env.kind/'execution.json',{'status':'complete','preservation':preserve(),'all_restored':True})
        self.index+=1
        if self.index<len(self.kinds):self.start()
        else:self.running=False;unreal.log('AAG CHECKPOINT ENVIRONMENTS COMPLETE: '+str(self.kinds))

def run(kinds=None):
    old=getattr(unreal,'_checkpoint_factory',None)
    if old and old.running:raise RuntimeError('Checkpoint capture running')
    if old and old.env:old.env.s.items={};old.env=None
    for key in ['_aag5_scene','_checkpoint_scene']:
        s=getattr(unreal,key,None)
        if s:s.items={}
    cap=getattr(unreal,'_aag5_capture',None)
    if cap:
        if cap.running:raise RuntimeError('Stage5A still running')
        cap.scene=None;cap.task=None
    u.release();preserve();unreal._checkpoint_factory=Factory(kinds or ['portable','industrial','avionics','gear'])

def open_existing(kind):
    """Bind a saved owned environment for configuration; never regenerate it."""
    old=getattr(unreal,'_checkpoint_factory',None)
    if old and old.running:raise RuntimeError('Wait for captures')
    if old and old.env:old.env.s.items={};old.env=None
    for key in ['_checkpoint_scene','_checkpoint_editor_environment']:
        old=getattr(unreal,key,None)
        if old:
            if hasattr(old,'s'):old.s.items={}
            elif hasattr(old,'items'):old.items={}
    u.release();preserve()
    e=Environment(kind);d=u.read(OUT/kind/'inventory.json')
    e.parts=d['parts'];e.ports=d['ports'];e.lamps=d['lamps'];e.cables=d['rules']['required_connections']
    e.nominal=u.snapshot(e.s.items);e.s.used=set(e.s.items)
    unreal._checkpoint_editor_environment=e
    return e
