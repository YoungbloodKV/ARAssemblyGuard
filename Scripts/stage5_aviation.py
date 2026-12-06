"""Stage 5A editor-only physical instrumentation fixture. UE 5.6.1; no packages.
Uses the earlier capture validation helpers read-only. All new assets are owned
under Stage5A. Prior levels, datasets, scripts and project settings are hashed.
"""
import copy, hashlib, importlib, json, math, time, traceback
from pathlib import Path
import unreal
import stage4_common as u
import stage5_spec as spec
importlib.reload(spec)
OUT=u.ROOT/'Saved/ARAssemblyGuard/Stage5A'
ASSETS='/Game/ARAssemblyGuard/Stage5A'
MEL=unreal.MaterialEditingLibrary
EAL=unreal.EditorAssetLibrary

def protected_files():
    files=[]
    for folder in ['Content','Dataset','Config','Scripts']:
        files.extend(p for p in (u.ROOT/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts
          and '/Stage5A/' not in p.as_posix() and 'stage5' not in p.name.lower() and p.name!='create_aviation_scene.py')
    files.append(u.ROOT/'ARAssemblyGuard.uproject')
    return {p.relative_to(u.ROOT).as_posix():u.sha(p) for p in files}

def preservation():
    before=u.read(OUT/'protected_files_before.json')
    changed=[name for name,digest in before.items() if not (u.ROOT/name).exists() or u.sha(u.ROOT/name)!=digest]
    if changed:raise RuntimeError('Earlier work changed: '+str(changed))
    return {'files_checked':len(before),'all_unchanged':True}

def own_asset(path,cls,factory):
    if EAL.does_asset_exist(path):
        a=unreal.load_asset(path)
        if EAL.get_metadata_tag(a,'AAGOwner')!=spec.OWNER:raise RuntimeError('Refusing unowned asset '+path)
        return a,False
    a=unreal.AssetToolsHelpers.get_asset_tools().create_asset(path.rsplit('/',1)[1],path.rsplit('/',1)[0],cls,factory)
    if not a:raise RuntimeError('Asset creation failed '+path)
    EAL.set_metadata_tag(a,'AAGOwner',spec.OWNER);return a,True

def materials(s):
    base,new=own_asset(ASSETS+'/Materials/M_Surface',unreal.Material,unreal.MaterialFactoryNew())
    if new or EAL.get_metadata_tag(base,'AAGShaderVersion')!='3':
        if not new:MEL.delete_all_material_expressions(base)
        tint=MEL.create_material_expression(base,unreal.MaterialExpressionVectorParameter)
        tint.set_editor_property('parameter_name','Tint');tint.set_editor_property('default_value',unreal.LinearColor(.1,.1,.1,1))
        albedo=MEL.create_material_expression(base,unreal.MaterialExpressionScalarParameter)
        albedo.set_editor_property('parameter_name','AlbedoScale');albedo.set_editor_property('default_value',1.)
        diffuse=MEL.create_material_expression(base,unreal.MaterialExpressionMultiply)
        assert MEL.connect_material_expressions(tint,'',diffuse,'A')
        assert MEL.connect_material_expressions(albedo,'',diffuse,'B')
        assert MEL.connect_material_property(diffuse,'',unreal.MaterialProperty.MP_BASE_COLOR)
        params={}
        for name,value,prop in [('Roughness',.4,unreal.MaterialProperty.MP_ROUGHNESS),('Metallic',0.,unreal.MaterialProperty.MP_METALLIC),('Specular',.15,unreal.MaterialProperty.MP_SPECULAR),('Glow',0.,None)]:
            n=MEL.create_material_expression(base,unreal.MaterialExpressionScalarParameter)
            n.set_editor_property('parameter_name',name);n.set_editor_property('default_value',value);params[name]=n
            if prop is not None:MEL.connect_material_property(n,'',prop)
        mult=MEL.create_material_expression(base,unreal.MaterialExpressionMultiply)
        assert MEL.connect_material_expressions(tint,'',mult,'A')
        assert MEL.connect_material_expressions(params['Glow'],'',mult,'B')
        assert MEL.connect_material_property(mult,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        EAL.set_metadata_tag(base,'AAGShaderVersion','3')
        MEL.recompile_material(base);EAL.save_loaded_asset(base)
    def instance(name,color,rough=.4,metal=0.,glow=0.):
        a,new=own_asset(ASSETS+'/Materials/MI_'+name,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
        MEL.set_material_instance_parent(a,base)
        MEL.update_material_instance(a)
        MEL.set_material_instance_vector_parameter_value(a,'Tint',unreal.LinearColor(*color,1))
        actual=MEL.get_material_instance_vector_parameter_value(a,'Tint')
        assert all(abs(x-y)<1e-5 for x,y in zip((actual.r,actual.g,actual.b),color))
        for p,v in [('Roughness',rough),('Metallic',metal),('Glow',glow),('AlbedoScale',.06 if name in spec.LAMPS else 1.)]:
            MEL.set_material_instance_scalar_parameter_value(a,p,v)
            assert abs(MEL.get_material_instance_scalar_parameter_value(a,p)-v)<1e-5
        MEL.update_material_instance(a);EAL.save_loaded_asset(a);s.materials[name]=a
    for row in [('Panel',(.045,.065,.075),.48,.6),('Rubber',(.008,.012,.016),.8,0.),('Dial',(.008,.012,.018),.5,0.),
                ('Rim',(.35,.40,.44),.22,1.),('Mirror',(.85,.88,.92),.025,1.),('Needle',(.95,.76,.2),.45,.1),
                ('Engraving',(.75,.85,.85),.45,0.,25.),('Band',(.03,.5,.18),.5,0.,7.),('AR',(.01,.7,1),.4,0.,180.),
                ('GlareEmitter',(.85,.9,1),.3,0.,2500.)]:instance(*row)
    for uid,lamp in spec.LAMPS.items():instance(uid,spec.COLORS[lamp['color']],.32,0.,.05)
    text_path=ASSETS+'/Materials/M_Text'
    if not EAL.does_asset_exist(text_path):
        mat=EAL.duplicate_asset('/Engine/EngineMaterials/DefaultTextMaterialOpaque',text_path)
        EAL.set_metadata_tag(mat,'AAGOwner',spec.OWNER);mat.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
        vertex=MEL.create_material_expression(mat,unreal.MaterialExpressionVertexColor)
        mult=MEL.create_material_expression(mat,unreal.MaterialExpressionMultiply);mult.set_editor_property('const_b',100.)
        MEL.connect_material_expressions(vertex,'',mult,'A');MEL.connect_material_property(mult,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        MEL.recompile_material(mat);EAL.save_loaded_asset(mat)
    else:
        mat=unreal.load_asset(text_path)
        if EAL.get_metadata_tag(mat,'AAGOwner')!=spec.OWNER:raise RuntimeError('Unowned text material')
    s.materials['Labels']=mat

def cylinder(s,uid,p,diameter,depth,mat,parent=None):
    a=s.mesh(uid,p,(diameter,diameter,depth),mat,'Cylinder',parent=parent)
    a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(unreal.Vector(0,-1,0)),False);return a

def line(s,uid,start,end,thick,mat,parent=None):
    v=unreal.Vector(*end)-unreal.Vector(*start)
    a=s.mesh(uid,tuple((x+y)/2 for x,y in zip(start,end)),(thick,thick,v.length()),mat,'Cylinder',parent=parent)
    a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(v),False);return a

def text(s,uid,value,x,z,size=7,y=-22,parent=None,color=(230,238,240)):
    return s.text(uid,value,(x,y,z),size,color,parent)

def build(s):
    materials(s)
    s.group('panel')
    s.mesh('panel_body',(0,8,175),(420,24,370),'Rubber',parent='panel')
    s.mesh('panel_face',(0,-5,175),(400,5,350),'Panel',parent='panel')
    s.mesh('glare_hood',(0,-12,364),(436,70,12),'Rubber',parent='panel')
    for x in (-203,203):s.mesh('panel_rail_'+str(x),(x,-8,175),(7,10,355),'Rim',parent='panel')
    for x in (-191,191):
        for z in (15,120,230,338):
            cylinder(s,'fastener_%s_%s'%(x,z),(x,-10,z),4,1.5,'Rim','panel')
            s.mesh('slot_%s_%s'%(x,z),(x,-11,z),(2.7,.6,.5),'Rubber',parent='panel')
    text(s,'fixture_title','AAG / AVIATION INSTRUMENT TRAINER',0,341,9,parent='panel')
    text(s,'fixture_notice','FICTIONAL SCALES / NOT AIRCRAFT EQUIPMENT',0,325,5,parent='panel')
    s.mesh('fixture_header_back',(0,-18,338),(290,3,29),'Rubber',parent='panel')
    for uid,l in spec.LAMPS.items():
        x,y,z=l['position'];s.group(uid,(x,y,z),'panel')
        cylinder(s,uid+'_housing',(x,-10,z),25,10,'Rim',uid)
        cylinder(s,uid+'_gasket',(x,-16,z),21,3,'Rubber',uid)
        s.mesh(uid+'_lens',(x,-20,z),(17,8,17),uid,'Sphere',parent=uid)
        # Raised lens, collar, physical ID and paired witness marks.
        text(s,uid+'_label',uid,x,z-18,7,parent=uid)
        for dx in (-15,15):s.mesh(uid+'_mark_'+str(dx),(x+dx,-12,z),(1,1,4),'Engraving',parent=uid)
        a=s.actor(uid+'_light',unreal.PointLight,(x,-29,z),parent=uid)
        c=a.get_component_by_class(unreal.PointLightComponent);c.set_editor_property('intensity_units',unreal.LightUnits.LUMENS)
        c.set_light_color(unreal.LinearColor(*spec.COLORS[l['color']],1));c.set_intensity(0.)
        c.set_editor_property('attenuation_radius',100.);c.set_editor_property('source_radius',6.);c.set_editor_property('cast_shadows',False)
    for uid,g in spec.GAUGES.items():
        x,y,z=g['position'];s.group(uid,(x,y,z),'panel')
        cylinder(s,uid+'_bezel',(x,-11,z),99,12,'Rim',uid)
        cylinder(s,uid+'_gasket',(x,-18,z),93,3,'Rubber',uid)
        cylinder(s,uid+'_face',(x,-20,z),86,1.5,'Dial',uid)
        for i in range(31):
            theta=math.radians(-135+i*9);major=i%5==0;r1=33 if major else 36;r2=40
            point=lambda r:(x-r*math.sin(theta),-22,z+r*math.cos(theta))
            line(s,uid+'_tick_%02d'%i,point(r1),point(r2),.9 if major else .45,'Engraving',uid)
            if major:
                value=g['minimum']+(g['maximum']-g['minimum'])*i/30
                text(s,uid+'_number_%02d'%i,'%g'%value,x-27*math.sin(theta),z+27*math.cos(theta),5.4,-23,uid)
        for i in range(25):
            a=spec.angle_for_reading(uid,g['nominal'][0])+(spec.angle_for_reading(uid,g['nominal'][1])-spec.angle_for_reading(uid,g['nominal'][0]))*i/24
            th=math.radians(a);s.mesh(uid+'_band_%02d'%i,(x-42*math.sin(th),-22,z+42*math.cos(th)),(1.5,1,1.5),'Band','Sphere',parent=uid)
        text(s,uid+'_id',uid+' / '+g['name'],x,z-10,5.4,-23,uid)
        text(s,uid+'_units',g['units']+' / SIM',x,z-19,4.7,-23,uid)
        s.group(uid+'_needle',(x,-25,z),uid)
        s.mesh(uid+'_needle_bar',(x,-25,z+12),(1.2,1.3,24),'Needle',parent=uid+'_needle')
        s.mesh(uid+'_needle_tip',(x,-25,z+24),(2.6,1.5,4),'Engraving','Cone',parent=uid+'_needle')
        cylinder(s,uid+'_hub',(x,-27,z),7,3,'Rim',uid)
    for uid,p in spec.SWITCHES.items():
        x,y,z=p;s.group(uid,p,'panel');cylinder(s,uid+'_nut',(x,-13,z),14,5,'Rim',uid)
        cylinder(s,uid+'_pivot',(x,-17,z),8,5,'Rubber',uid)
        s.group(uid+'_lever',(x,-20,z),uid)
        line(s,uid+'_stem',(x,-20,z),(x,-36,z),2.8,'Rim',uid+'_lever')
        s.mesh(uid+'_cap',(x,-37,z),(7,7,7),'White','Sphere',parent=uid+'_lever')
        text(s,uid+'_upper','UP',x,z+19,5,parent=uid)
        text(s,uid+'_lower','DN',x,z-18,5,parent=uid)
        text(s,uid+'_id',uid,x,z-28,6,parent=uid)
    for uid,p in spec.BUTTONS.items():
        x,y,z=p;s.group(uid,p,'panel');cylinder(s,uid+'_housing',(x,-13,z),18,7,'Rim',uid)
        # An annular collar leaves a real opening; a solid disk would conceal
        # the black button cap when depressed and falsely resemble a lit lamp.
        s.group(uid+'_witness',(x,-19,z),uid)
        for n in range(24):
            th=2*math.pi*n/24
            cylinder(s,uid+'_collar_%02d'%n,(x+7*math.cos(th),-19,z+7*math.sin(th)),2,9,'Engraving',uid+'_witness')
        cylinder(s,uid+'_cap',(x,-26,z),13,5,'Rubber',uid)
        text(s,uid+'_id',uid,x,z-16,6,parent=uid)
    # A genuine reflective surface; no duplicated lights, virtual geometry or painted reflections.
    s.mesh('reflective_console',(0,-150,3),(400,280,6),'Mirror')
    for x in (-205,205):s.mesh('console_edge_'+str(x),(x,-145,0),(10,300,15),'Panel')
    s.mesh('console_front',(0,-293,0),(420,8,14),'Panel')
    s.mesh('floor',(0,-150,-35),(1800,1400,30),'Concrete')
    s.mesh('back_wall',(0,190,230),(1000,25,540),'Wall')
    for x in (-330,330):
        s.mesh('bulkhead_'+str(x),(x,40,210),(18,270,480),'Panel')
        for z in (60,160,260,360):s.mesh('rib_%s_%s'%(x,z),(x,-100,z),(24,12,8),'Rim')
    for x in (-150,150):s.mesh('bench_leg_'+str(x),(x,-100,-12),(12,190,36),'Rubber')
    s.light('ambient',(0,-410,460),(0,0,175),85000,450)
    s.light('key',(350,-260,380),(0,0,175),60000,180)
    s.light('inspection',(-280,-220,330),(0,0,160),0,18)
    s.light('glare',(-50,-380,370),(0,-150,3),0,160)
    s.mesh('glare_strip',(-222,-30,230),(6,5,54),'GlareEmitter')
    for uid,cfg in spec.CAMERAS.items():
        a=s.camera('Camera_'+uid,cfg['position'],cfg['target'],cfg['fov']);cc=a.get_component_by_class(unreal.CameraComponent)
        pp=cc.get_editor_property('post_process_settings')
        for name,value in [('lumen_reflection_quality',4.),('lumen_scene_detail',4.),('bloom_intensity',.35)]:
            pp.set_editor_property('override_'+name,True);pp.set_editor_property(name,value)
        cc.set_editor_property('post_process_settings',pp)
    s.group('occluder');s.mesh('occluder_plate',(29,-40,310),(22,5,20),'Rubber',parent='occluder')
    s.group('ar_highlight');s.group('ar_arrow')
    for ix in (-1,1):
        for iz in (-1,1):
            s.mesh('ar_h_%s_%s'%(ix,iz),(0,0,0),(7,1,1),'AR',parent='ar_highlight')
            s.mesh('ar_v_%s_%s'%(ix,iz),(0,0,0),(1,1,7),'AR',parent='ar_highlight')
    line(s,'ar_shaft',(0,0,0),(0,0,20),1.5,'AR','ar_arrow')
    s.mesh('ar_head',(0,0,0),(5,5,8),'AR','Cone',parent='ar_arrow')
    s.sign('ar_instruction','INSPECT L03',(0,-45,380),300,24,12,'Rubber',(120,245,255))
    configure(s,spec.BASE);s.save()

def set_lamp(s,uid,on,brightness=1.):
    if uid not in spec.LAMPS or not 0.1<=brightness<=4:raise ValueError('Lamp brightness must be 0.1..4; use on=False to extinguish')
    value=250.*brightness if on else .05
    MEL.set_material_instance_scalar_parameter_value(s.materials[uid],'Glow',value)
    assert abs(MEL.get_material_instance_scalar_parameter_value(s.materials[uid],'Glow')-value)<1e-4
    s.items[uid+'_light'].get_component_by_class(unreal.PointLightComponent).set_intensity(500.*brightness if on else 0.)

def set_gauge(s,uid,value):
    theta=math.radians(spec.angle_for_reading(uid,value))
    s.items[uid+'_needle'].set_actor_rotation(unreal.MathLibrary.make_rot_from_z(unreal.Vector(-math.sin(theta),0,math.cos(theta))),False)

def set_switch(s,uid,value):
    if uid not in spec.SWITCHES or value not in ('UP','DOWN'):raise ValueError('Unknown switch or position')
    s.items[uid+'_lever'].set_actor_rotation(unreal.Rotator(roll=35 if value=='UP' else -35),False)

def set_button(s,uid,pressed):
    p=spec.BUTTONS[uid];s.items[uid+'_cap'].set_actor_location(unreal.Vector(p[0],-19 if pressed else -26,p[2]),False,False)

def set_ar(s,cfg):
    p=spec.LAMPS[cfg['target']]['position'];x,y,z=p;y=-40
    for ix in (-1,1):
        for iz in (-1,1):
            s.items['ar_h_%s_%s'%(ix,iz)].set_actor_location(unreal.Vector(x+ix*10,y,z+iz*14),False,False)
            s.items['ar_v_%s_%s'%(ix,iz)].set_actor_location(unreal.Vector(x+ix*14,y,z+iz*10),False,False)
    tip=unreal.Vector(x+17,y,z);start=tip+unreal.Vector(28,0,22);direction=(tip-start).normal()
    a=s.items['ar_shaft'];v=tip-direction*8-start;a.set_actor_location(start+v*.5,False,False)
    a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(v),False);a.set_actor_scale3d(unreal.Vector(.015,.015,v.length()/100))
    a=s.items['ar_head'];a.set_actor_location(tip-direction*4,False,False);a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(direction),False)
    for uid,key in [('ar_arrow','arrow'),('ar_highlight','highlight'),('ar_instruction','instruction')]:s.show(uid,cfg[key])
    s.text_value('ar_instruction_text',cfg['text'])

def configure(s,cfg):
    for uid,p in cfg['lamps'].items():set_lamp(s,uid,p['on'],p['brightness'])
    for uid,v in cfg['gauges'].items():set_gauge(s,uid,v)
    for uid,v in cfg['switches'].items():set_switch(s,uid,v)
    for uid,v in cfg['buttons'].items():set_button(s,uid,v)
    lightcfg=spec.LIGHTING[cfg['lighting']]
    for uid,intensity in lightcfg.items():s.items[uid].get_component_by_class(unreal.RectLightComponent).set_intensity(intensity)
    s.show('glare_strip',cfg['lighting']=='glare')
    a=s.items['inspection'];a.set_actor_location(unreal.Vector(*cfg['inspection_position']),False,False)
    a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*cfg['inspection_position']),unreal.Vector(*cfg['inspection_target'])),False)
    for uid,default in spec.CAMERAS.items():
        c=copy.deepcopy(default);c.update(cfg['camera_overrides'].get(uid,{}));a=s.items['Camera_'+uid]
        a.set_actor_location(unreal.Vector(*c['position']),False,False)
        a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(unreal.Vector(*c['position']),unreal.Vector(*c['target'])),False)
        comp=a.get_component_by_class(unreal.CameraComponent);comp.set_field_of_view(c['fov'])
        pp=comp.get_editor_property('post_process_settings');pp.set_editor_property('auto_exposure_bias',cfg['exposure'])
        comp.set_editor_property('post_process_settings',pp)
    s.show('occluder',cfg['occlusion']);set_ar(s,cfg['ar'])

def measured_state(s):
    lamps={}
    for uid in spec.LAMPS:
        glow=MEL.get_material_instance_scalar_parameter_value(s.materials[uid],'Glow')
        intensity=s.items[uid+'_light'].get_component_by_class(unreal.PointLightComponent).get_editor_property('intensity')
        lamps[uid]={'on':glow>1,'emissive_multiplier':float(glow),'point_light_lumens':float(intensity),'brightness':round(glow/250.,5) if glow>1 else None}
        assert (glow>1)==(intensity>0)
    gauges={}
    for uid in spec.GAUGES:
        direction=s.items[uid+'_needle'].get_actor_up_vector();angle,value=spec.reading_from_direction(uid,direction.x,direction.z)
        gauges[uid]={'angle_degrees':round(angle,5),'reading':round(value,5),'units':spec.GAUGES[uid]['units'],'needle_world_up':u.xyz(direction)}
    switches={uid:'UP' if s.items[uid+'_cap'].get_actor_location().z>p[2] else 'DOWN' for uid,p in spec.SWITCHES.items()}
    buttons={uid:s.items[uid+'_cap'].get_actor_location().y>-22 for uid in spec.BUTTONS}
    cameras={}
    for uid in spec.CAMERAS:
        a=s.items['Camera_'+uid];c=a.get_component_by_class(unreal.CameraComponent)
        cameras[uid]={'location':u.xyz(a.get_actor_location()),'rotation':list(u.rr(a.get_actor_rotation())),
          'fov':c.get_editor_property('field_of_view'),'exposure':c.get_editor_property('post_process_settings').get_editor_property('auto_exposure_bias')}
    return {'lamps':lamps,'gauges':gauges,'switches':switches,'buttons':buttons,'cameras':cameras,
      'lighting':{uid:float(s.items[uid].get_component_by_class(unreal.RectLightComponent).get_editor_property('intensity')) for uid in spec.LIGHTING['normal']},
      'occlusion':not s.items['occluder'].get_editor_property('hidden'),
      'ar':{key:not s.items[uid].get_editor_property('hidden') for key,uid in [('arrow','ar_arrow'),('highlight','ar_highlight'),('instruction','ar_instruction')]}}

def assert_configuration(s,cfg):
    state=measured_state(s)
    for uid,p in cfg['lamps'].items():
        assert state['lamps'][uid]['on']==p['on']
        if p['on']:assert abs(state['lamps'][uid]['brightness']-p['brightness'])<.001
    for uid,v in cfg['gauges'].items():assert abs(state['gauges'][uid]['reading']-v)<.001
    assert state['switches']==cfg['switches'],('Toggle geometry differs',state['switches'],cfg['switches'])
    assert state['buttons']==cfg['buttons'],('Button geometry differs',state['buttons'],cfg['buttons'])
    assert state['lighting']==spec.LIGHTING[cfg['lighting']]
    return state

def inventory(s):
    return {'level':spec.LEVEL,'owner':spec.OWNER,'engine':unreal.SystemLibrary.get_engine_version(),'seed':spec.SEED,
      'actor_count':len(s.items),'stable_actor_ids':sorted(s.items),'lamps':spec.LAMPS,'gauges':spec.GAUGES,'switches':spec.SWITCHES,
      'push_buttons':spec.BUTTONS,'cameras':spec.CAMERAS,'lighting_presets':spec.LIGHTING,'fictional_rules':spec.FICTIONAL_RULES,
      'configurable_parameters':list(spec.BASE),'rendering':{'resolution':[1600,900],'reflection_method':'Existing project Lumen; camera quality override 4',
       'runtime_console_values':{key:unreal.SystemLibrary.get_console_variable_int_value(key) for key in
         ['r.ReflectionMethod','r.DynamicGlobalIlluminationMethod','r.Lumen.Reflections.Allow','r.Lumen.HardwareRayTracing','sg.ReflectionQuality']},
       'reflector':'reflective_console: metallic=1, roughness=0.025, top at world Z=6 cm','reflection_verification':'Requires matched rendered AV_009 and AV_010 visual review'},
      'source_assets':['/Engine/BasicShapes/Cube','/Engine/BasicShapes/Cylinder','/Engine/BasicShapes/Sphere','/Engine/BasicShapes/Cone',
       '/Game/ARAssemblyGuard/Stage2/Materials (read-only reuse)'],'new_materials':[a.get_path_name() for a in s.materials.values() if a.get_path_name().startswith(ASSETS)]}

class BaselineCapture:
    def __init__(self,s,jobs):
        self.scene=s;self.jobs=jobs;self.index=0;self.phase='apply';self.running=True;self.task=None
        self.baseline=u.snapshot(s.items);self.baseline_extra=assert_configuration(s,spec.BASE)
        self.report={'status':'running','level':spec.LEVEL,'resolution':[1600,900],'captures':[],
          'scene_actor_count':len(s.items),'engine':unreal.SystemLibrary.get_engine_version(),'visual_review':'pending','benchmark_generated':False}
        self.handle=unreal.register_slate_post_tick_callback(self.tick);unreal._aag5_capture=self
        u.write(OUT/'capture_report.json',self.report)
    def restore(self):
        configure(self.scene,spec.BASE);u.restore(self.scene.items,self.baseline)
        if measured_state(self.scene)!=self.baseline_extra:raise RuntimeError('Extended material/light/camera state did not restore')
    def tick(self,delta):
        try:self.step()
        except Exception:
            self.report.update(status='failed',error=traceback.format_exc());unreal.unregister_slate_post_tick_callback(self.handle);self.running=False
            try:self.restore()
            except Exception:self.report['restore_error']=traceback.format_exc()
            u.write(OUT/'capture_report.json',self.report);unreal.log_error(self.report['error'])
    def step(self):
        s=self.scene;s.require();job=self.jobs[self.index]
        if self.phase=='apply':
            self.restore();configure(s,job['config']);self.active_extra=assert_configuration(s,job['config'])
            s.view('Camera_'+job['camera']);unreal.AutomationLibrary.finish_loading_before_screenshot()
            self.active=u.snapshot(s.items);self.frames=0;self.since=time.monotonic();self.phase='settle'
        elif self.phase=='settle':
            self.frames+=1
            if self.frames<140 or time.monotonic()-self.since<6:return
            if not u.equivalent(self.active,u.snapshot(s.items)) or self.active_extra!=measured_state(s):raise RuntimeError('State changed during render settle')
            self.file=OUT/'images'/(job['id']+'.png');self.file.parent.mkdir(parents=True,exist_ok=True)
            self.old=self.file.stat().st_mtime_ns if self.file.exists() else None
            self.task=unreal.AutomationLibrary.take_high_res_screenshot(1600,900,str(self.file),camera=s.items['Camera_'+job['camera']],delay=2.)
            if not self.task:raise RuntimeError('Screenshot task unavailable')
            self.stable=0;self.last=None;self.since=time.monotonic();self.phase='capture'
        else:
            if time.monotonic()-self.since>150:raise RuntimeError('Screenshot timeout')
            if not self.task.is_task_done() or not self.file.exists():return
            st=self.file.stat()
            if st.st_mtime_ns==self.old:return
            stamp=(st.st_mtime_ns,st.st_size);self.stable=self.stable+1 if stamp==self.last else 0;self.last=stamp
            if self.stable<3:return
            png=u.check_png(self.file)
            if not u.equivalent(self.active,u.snapshot(s.items)) or self.active_extra!=measured_state(s):raise RuntimeError('State changed during capture')
            record={'id':job['id'],'purpose':job['purpose'],'image':str(self.file),'camera':job['camera'],'configuration':job['config'],
              'actual_scene_state':self.active_extra,'png':png,'visual_review':'pending','seed':spec.SEED,
              'gauge_reading_rule':'angle=atan2(-needle_world_up.x, needle_world_up.z); reading=min+(angle+135)/270*(max-min)'}
            u.write(OUT/'configurations'/(job['id']+'.json'),record);self.restore()
            self.report['captures'].append({'id':job['id'],'png':png,'state_restored':True})
            self.index+=1;self.phase='apply'
            if self.index==len(self.jobs):
                unreal.unregister_slate_post_tick_callback(self.handle);self.running=False
                for uid in spec.LAMPS:EAL.save_loaded_asset(s.materials[uid])
                s.view('Camera_Overview');s.save();self.report.update(status='complete',all_restored=True,preservation=preservation())
                u.write(OUT/'capture_report.json',self.report)
                u.write(OUT/'verification_report.json',{'status':'rendered_pending_visual_review','captures':len(self.jobs),
                  'all_scene_states_restored':True,'preservation':preservation(),'reflection_verified':False,
                  'level_saved':spec.LEVEL,'benchmark_generated':False,'ai_evaluation_implemented':False})
                unreal.log('AAG STAGE5A CAPTURES COMPLETE: '+str(len(self.jobs))+' verified PNGs; visual review pending.')
            else:u.write(OUT/'capture_report.json',self.report)

def run(capture=True):
    previous=getattr(unreal,'_aag5_capture',None)
    if previous and previous.running:raise RuntimeError('Stage5A capture is still running')
    if previous:
        if previous.scene:
            previous.restore();previous.scene.save();previous.scene.items={}
        previous.scene=None;previous.task=None
    old=getattr(unreal,'_aag5_scene',None)
    if old:old.items={}
    u.release()
    OUT.mkdir(parents=True,exist_ok=True)
    if not (OUT/'protected_files_before.json').exists():u.write(OUT/'protected_files_before.json',protected_files())
    preservation()
    s=u.Scene(spec.LEVEL,spec.OWNER);unreal._aag5_scene=s
    try:build(s)
    except Exception:
        # Save only this owned partial construction so a corrected rerun can upsert it.
        s.require();s.ls.save_current_level();raise
    count=len(s.items);before={uid:a.get_path_name() for uid,a in s.items.items()}
    # An immediate idempotency pass verifies stable actor identity, not just counts.
    s.used=set();build(s)
    assert count==len(s.items) and before=={uid:a.get_path_name() for uid,a in s.items.items()}
    u.write(OUT/'inventory.json',inventory(s));u.write(OUT/'fictional_specification.json',spec.FICTIONAL_RULES)
    u.write(OUT/'build_report.json',{'level_saved':spec.LEVEL,'actor_count':count,'second_build_same_actor_identities':True,
      'unique_actor_ids':True,'preservation':preservation(),'engine':unreal.SystemLibrary.get_engine_version()})
    if capture:BaselineCapture(s,spec.BASELINES)
    return s
