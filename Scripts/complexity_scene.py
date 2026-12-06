"""Actual isolated UE geometry and six-layer controls for Complexity Revision03."""
import copy,math
import unreal
import stage4_common as u,stage5_aviation as av,stage5_spec as spec
import stage7_geometry as geo,stage7_runtime as rt,stage6cd_reference as cd
import complexity_registry as reg
BASE_OWNER='ARAssemblyGuard.Stage7.Complexity03.Base'
EXTRA_OWNER='ARAssemblyGuard.Stage7.Complexity03.Extensions'

def material(s,name,color,rough=.5,metal=0.,opacity=None):
    eal=unreal.EditorAssetLibrary;mel=unreal.MaterialEditingLibrary;path=reg.ASSETS+'/Materials/'+name
    if eal.does_asset_exist(path):
        m=unreal.load_asset(path);assert eal.get_metadata_tag(m,'AAGOwner')==EXTRA_OWNER
    else:
        m=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,reg.ASSETS+'/Materials',unreal.Material,unreal.MaterialFactoryNew())
        eal.set_metadata_tag(m,'AAGOwner',EXTRA_OWNER);m.set_editor_property('two_sided',True)
        if opacity is not None:m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT)
        c=mel.create_material_expression(m,unreal.MaterialExpressionConstant3Vector);c.set_editor_property('constant',unreal.LinearColor(*color,1))
        assert mel.connect_material_property(c,'',unreal.MaterialProperty.MP_BASE_COLOR)
        for prop,value in [(unreal.MaterialProperty.MP_ROUGHNESS,rough),(unreal.MaterialProperty.MP_METALLIC,metal)]+([(unreal.MaterialProperty.MP_OPACITY,opacity)] if opacity is not None else []):
            node=mel.create_material_expression(m,unreal.MaterialExpressionConstant);node.set_editor_property('r',value)
            assert mel.connect_material_property(node,'',prop)
        mel.recompile_material(m);assert eal.save_loaded_asset(m)
    s.materials[name]=m

class Environment(rt.Environment):
    def __init__(self,kind):
        self.xready=False
        # Only module-local destinations change. Source generators and their files remain intact.
        geo.ASSETS=reg.ASSETS;geo.OWNER=BASE_OWNER
        super().__init__(kind)
        s=self.s;self.base_used=set(s.used);s.owner=EXTRA_OWNER
        for args in [('XGlass',(.38,.56,.64),.08,.1,.1),('XFrost',(.55,.63,.65),.92,0,.91),
                     ('XMetal',(.34,.4,.44),.07,1,None),('XRust',(.2,.06,.018),.92,0,None),
                     ('XDark',(.012,.015,.018),.8,0,None),('XIvory',(.7,.68,.58),.75,0,None)]:material(s,*args)
        s.group('x3_background',parent='f7_layer2');s.group('x3_foreground',parent='f7_layer3')
        s.group('x3_physical',parent='f7_layer1')
        self.build_background();self.build_guard();self.build_surface()
        s.light('x3_inspection',(-350,-170,430),(0,0,220),0,20)
        s.light('x3_secondary',(300,-120,320),(0,0,220),0,50)
        self.extra_ids=set(s.used)-self.base_used
        s.owner=BASE_OWNER;s.used=set(self.base_used)
        self.optical_baseline=self.optical_state()
        self.pp_baseline=s.items['f7_camera'].get_component_by_class(unreal.CameraComponent).get_editor_property('post_process_settings')
        self.hide_extensions()
        self.base=u.snapshot(s.items);self.base_lights=self.light_state();self.xready=True
        if self.e:self.e.nominal=self.base
        self.base_extra=self.measure();self.default_extra=None;self.save()
        u.write(reg.OUT/(kind+'_inventory.json'),{'level':self.level,'source':rt.SOURCES[kind],'actor_count':len(s.items),
           'primary_parts':list(self.e.parts) if self.e else list(spec.LAMPS)+list(spec.GAUGES)+list(spec.SWITCHES)+list(spec.BUTTONS),
           'extension_actors':sorted(self.extra_ids),'unique_actor_ids':len(set(s.items)),
           'baseline_physical_fingerprint':self.fingerprint(),'fictional_only':True})

    def build_background(self):
        s=self.s;p='x3_background'
        for sign in [-1,1]:
            x=sign*460;q='x3_storage'+str(sign);s.group(q,(x,80,0),p)
            for dx in [-70,70]:s.mesh(q+'_leg'+str(dx),(x+dx,110,160),(7,70,320),'Rim',parent=q)
            for z in [45,140,235,320]:s.mesh(q+'_shelf'+str(z),(x,110,z),(154,80,6),'Panel',parent=q)
            for i in range(6):
                xx=x-45+(i%3)*45;z=75+(i//3)*100
                s.mesh(q+'_bin'+str(i),(xx,100,z),(38,58,48),'MachineBlue' if i%2 else 'MachineTan',parent=q)
                s.sign(q+'_tag'+str(i),'BIN '+str(i+1),(xx,69,z),33,10,4,'Rubber',parent=q)
            av.cylinder(s,q+'_valve',(x,60,285),33,5,'WireOchre',q)
            for angle in [0,60,120]:
                a=math.radians(angle);av.line(s,q+'_spoke'+str(angle),(x-15*math.cos(a),56,285-15*math.sin(a)),(x+15*math.cos(a),56,285+15*math.sin(a)),2,'Rim',q)
            s.sign(q+'_warning','CAUTION / AUX-'+('01' if sign<0 else '02'),(x,65,350),150,25,8,'Rubber',(255,185,70),q)
        s.group('x3_spare',(300,-75,130),p)
        s.mesh('x3_spare_housing',(300,-75,130),(76,54,43),'Panel',parent='x3_spare')
        s.sign('x3_spare_id','SP-A07 / SPARE',(300,-104,141),82,14,5,'Rubber',parent='x3_spare')
        for x in [280,320]:av.cylinder(s,'x3_spare_socket'+str(x),(x,-106,121),13,5,'Rim','x3_spare')
        s.mesh('x3_reflective_door',(-310,55,260),(110,5,140),'XMetal',parent=p)
        s.sign('x3_neighbor_warning','FAULT / AUX-02',(335,-80,330),160,28,9,'Rubber',(255,100,70),p)
        s.mesh('x3_neighbor_lens',(335,-85,305),(12,6,12),'BGRed','Sphere',parent=p)
        # A foreground tool has its own world transform; moving it cannot modify equipment.
        s.group('x3_tool',(95,-130,240),'x3_foreground')
        av.line(s,'x3_tool_shank',(70,-135,205),(115,-135,280),8,'Rim','x3_tool')
        s.mesh('x3_tool_head',(122,-135,289),(33,9,24),'Rim',r=(0,0,-25),parent='x3_tool')

    def build_guard(self):
        s=self.s;s.group('x3_guard',parent='x3_foreground')
        s.mesh('x3_guard_pane',(0,-95,250),(205,2,165),'XGlass',parent='x3_guard')
        s.mesh('x3_guard_second',(0,-104,250),(205,2,165),'XGlass',parent='x3_guard')
        for x in [-104,104]:s.mesh('x3_guard_edge'+str(x),(x,-96,250),(3,5,170),'Rim',parent='x3_guard')
        for z in [166,334]:s.mesh('x3_guard_rail'+str(z),(0,-96,z),(210,5,3),'Rim',parent='x3_guard')
        s.sign('x3_guard_tag','INSPECTION GUARD',(0,-102,155),150,15,7,'Rubber',parent='x3_guard')

    def build_surface(self):
        s=self.s;p='x3_physical';s.group('x3_coupon',(-155,-20,260),p)
        s.mesh('x3_coupon_plate',(-155,-20,260),(100,5,80),'XIvory',parent='x3_coupon')
        s.sign('x3_coupon_id','S1     S2',(-155,-25,309),100,15,8,'Rubber',parent='x3_coupon')
        s.group('x3_scratch',parent='x3_coupon')
        pts=[[-182,-23.2,284],[-175,-23.2,274],[-179,-23.2,263],[-168,-23.2,251],[-173,-23.2,235]]
        for i in range(4):av.line(s,'x3_scratch_'+str(i),pts[i],pts[i+1],1.6,'XDark','x3_scratch')
        av.line(s,'x3_seam',(-135,-23.2,287),(-135,-23.2,233),1.6,'XDark','x3_coupon')
        s.group('x3_stain',parent='x3_coupon')
        for i,(x,z) in enumerate([(-184,276),(-175,268),(-179,255),(-169,248)]):
            av.cylinder(s,'x3_stain_'+str(i),(x,-23.5,z),17,1,'XRust','x3_stain')
        s.mesh('x3_bent_edge',(-105,-24,260),(4,25,80),'XMetal',r=(0,0,0),parent='x3_coupon')

    def hide_extensions(self):
        for uid in ['x3_background','x3_foreground','x3_coupon']:self.s.show(uid,False)
    def save(self):
        assert {uid for uid,a in self.s.items.items() if EXTRA_OWNER in [str(t) for t in a.tags]}==self.extra_ids
        self.s.save();self.save_materials()
    def optical_state(self):
        out={}
        for uid,a in self.s.items.items():
            c=a.get_component_by_class(unreal.RectLightComponent)
            if not c:continue
            color=c.get_editor_property('light_color')
            out[uid]={'intensity':float(c.get_editor_property('intensity')),'temperature':float(c.get_editor_property('temperature')),
              'color':[color.r,color.g,color.b,color.a],'use_temperature':c.get_editor_property('use_temperature'),
              'width':float(c.get_editor_property('source_width')),'height':float(c.get_editor_property('source_height')),
              'radius':float(c.get_editor_property('attenuation_radius'))}
        return out
    def reset(self):
        super().reset()
        if not self.xready:return
        for uid,d in self.optical_baseline.items():
            c=self.s.items[uid].get_component_by_class(unreal.RectLightComponent)
            c.set_intensity(d['intensity']);c.set_temperature(d['temperature'])
            c.set_editor_property('light_color',unreal.Color(*d['color']));c.set_editor_property('use_temperature',d['use_temperature'])
            for k,v in [('source_width',d['width']),('source_height',d['height']),('attenuation_radius',d['radius'])]:c.set_editor_property(k,v)
        self.s.items['f7_camera'].get_component_by_class(unreal.CameraComponent).set_editor_property('post_process_settings',self.pp_baseline)
        self.current_extension=None

    def apply_extension(self,cfg):
        base=copy.deepcopy(cfg['base']);cam=cfg['camera'] if cfg['layers']['camera'] else reg.camera(self.kind,'front')
        base['camera']=cam;super().apply({'config':base,'camera':cam});s=self.s;self.current_extension=copy.deepcopy(cfg)
        # All extras are built once and upserted on rerun. No fault deletes source geometry.
        bg=cfg['layers']['background'] and cfg['background']['layout']!='none'
        s.show('x3_background',bg)
        for sign in [-1,1]:s.show('x3_storage'+str(sign),bg and (cfg['background']['layout']=='storage' or sign==cfg['background']['shelf_side']))
        s.show('x3_neighbor_warning',bg and cfg['background']['layout']=='neighbor_fault')
        s.show('x3_neighbor_lens',bg and cfg['background']['layout']=='neighbor_fault')
        s.items['x3_spare'].set_actor_location(unreal.Vector(300+cfg['background']['spare_offset_cm'],-75,130),False,False)
        s.show('x3_foreground',cfg['layers']['foreground']);s.show('x3_tool',cfg['layers']['foreground'] and cfg['foreground']['enabled'])
        s.items['x3_tool'].set_actor_location(unreal.Vector(95,-130,240)+unreal.Vector(*cfg['foreground']['tool_offset_cm']),False,False)
        cover=cfg['cover'];s.show('x3_guard',cfg['layers']['foreground'] and cover!='none')
        s.show('x3_guard_second',cfg['layers']['foreground'] and cover=='overlap')
        mat='XFrost' if cover=='frosted' else 'Panel' if cover=='opaque' else 'XGlass'
        s.items['x3_guard_pane'].static_mesh_component.set_material(0,s.materials[mat])
        for uid,d in cfg['physical'].items():
            if uid not in s.items:raise ValueError(uid)
            if 'scale' in d:s.items[uid].set_actor_scale3d(unreal.Vector(*d['scale']))
            if 'offset' in d:s.items[uid].set_actor_location(unreal.Vector(*self.base[uid]['location'])+unreal.Vector(*d['offset']),False,False)
            if 'rotation' in d:s.items[uid].set_actor_rotation(unreal.Rotator(pitch=d['rotation'][0],yaw=d['rotation'][1],roll=d['rotation'][2]),False)
            if 'present' in d:s.show(uid,d['present'])
        if self.e:self.route_primary(base['primary_cable_upgrade'])
        surface=cfg['surface'];s.show('x3_coupon',cfg['layers']['physical'] and surface!='none')
        s.show('x3_scratch',surface=='scratch');s.show('x3_stain',surface=='stain')
        if surface=='bent':s.items['x3_bent_edge'].set_actor_rotation(unreal.Rotator(yaw=35),False)
        for n,o in enumerate(base['ar']):
            drift=unreal.Vector(*o.get('registration_offset_cm',[0,0,0]))
            if o.get('camera_drift_per_cm'):drift+=unreal.Vector(cam['position'][0]*o['camera_drift_per_cm'],0,0)
            s.items['f7_ar'+str(n)].set_actor_location(drift,False,False)
            g=s.items['f7_ar'+str(n)+'_ghost']
            if 'ghost_scale' in o:g.set_actor_scale3d(unreal.Vector(*o['ghost_scale']))
            if 'ghost_rotation' in o:g.set_actor_rotation(unreal.Rotator(pitch=o['ghost_rotation'][0],yaw=o['ghost_rotation'][1],roll=o['ghost_rotation'][2]),False)
        a=s.items['f7_camera'];rotation=a.get_actor_rotation();rotation.roll=cam.get('roll',0);a.set_actor_rotation(rotation,False)
        self.apply_optics(cfg['optics'] if cfg['layers']['optical'] else reg.OPTICS['normal'])
        self.camera_clearance()

    def apply_optics(self,o):
        s=self.s
        for uid,d in self.optical_baseline.items():
            c=s.items[uid].get_component_by_class(unreal.RectLightComponent)
            factor=o.get('key_factor',1) if uid=='key' else o.get('ambient_factor',1)
            # Apply factors to already sampled lighting; instrument PointLights are untouched.
            c.set_intensity(c.get_editor_property('intensity')*factor)
        for uid,secondary in [('x3_inspection',False),('x3_secondary',True)]:
            a=s.items[uid];c=a.get_component_by_class(unreal.RectLightComponent)
            p=[300,-120,320] if secondary else o.get('position',[-350,-170,430])
            a.set_actor_location(unreal.Vector(*p),False,False)
            a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a.get_actor_location(),unreal.Vector(0,0,220)),False)
            c.set_intensity(100000 if secondary and o.get('secondary') else 0 if secondary else o.get('inspection_lumens',0))
            c.set_editor_property('source_width',o.get('source_width',20));c.set_editor_property('source_height',o.get('source_width',20))
            c.set_editor_property('attenuation_radius',o.get('radius',4000));c.set_editor_property('use_temperature',False)
            color=[.08,.25,1] if secondary else o.get('color',[1,1,1]);c.set_light_color(unreal.LinearColor(*color,1))
        comp=s.items['f7_camera'].get_component_by_class(unreal.CameraComponent);pp=comp.get_editor_property('post_process_settings')
        pp.set_editor_property('auto_exposure_bias',o.get('exposure',-7));comp.set_editor_property('post_process_settings',pp)
        if 'glare_strip' in s.items:s.show('glare_strip',o.get('glare',False))

    def camera_clearance(self):
        p=self.s.items['f7_camera'].get_actor_location();hits=[]
        for uid,a in self.s.items.items():
            if a.get_editor_property('hidden') or not isinstance(a,unreal.StaticMeshActor):continue
            mc=a.get_component_by_class(unreal.StaticMeshComponent)
            if not mc or not mc.get_editor_property('static_mesh') or isinstance(a,unreal.SplineMeshActor):continue
            origin,extent=a.get_actor_bounds(False)
            if all(abs(getattr(p,k)-getattr(origin,k))<getattr(extent,k)+1. for k in ['x','y','z']):hits.append(uid)
        if hits:raise RuntimeError('Camera intersects conservative geometry bounds: '+str(hits))
        self.camera_intersections=hits
    def measure(self):
        r=super().measure()
        if not self.xready:return r
        r['extension_physical']={'scales':{uid:u.xyz(self.s.items[uid].get_actor_scale3d()) for uid in self.e.parts} if self.e else {},
          'surface':{uid:{'present':not self.s.items[uid].get_editor_property('hidden'),'location':u.xyz(self.s.items[uid].get_actor_location()),'rotation':u.rr(self.s.items[uid].get_actor_rotation())}
            for uid in ['x3_coupon','x3_scratch','x3_stain','x3_bent_edge']}}
        return r
    def fingerprint(self):
        r=self.measure();return reg.base.digest(cd.rounded({'primary':cd.physical(r),'extension':r.get('extension_physical')}))
    def extra_record(self):
        r=super().extra_record()
        if not self.xready:return r
        s=self.s;ar=[]
        for n,o in enumerate(self.current['ar']):
            head=s.items['f7_ar'+str(n)+'_head'];tip=head.get_actor_location()+head.get_actor_up_vector()*6
            target=s.items[o['target']].get_actor_location();offset=unreal.Vector(*o.get('tip_offset_cm',[12,-65,0]));g=s.items['f7_ar'+str(n)+'_ghost']
            ar.append({'text':str(s.items['f7_ar'+str(n)+'_banner_text'].get_component_by_class(unreal.TextRenderComponent).get_editor_property('text')),
              'target_id':o['target'],'target_cm':u.xyz(target),'arrow_tip_cm':u.xyz(tip),'expected_tip_cm':u.xyz(target+offset),
              'registration_error_cm':float((tip-target-offset).length()),'ghost_location_cm':u.xyz(g.get_actor_location()),
              'ghost_scale':u.xyz(g.get_actor_scale3d()),'ghost_rotation':u.rr(g.get_actor_rotation()),'ghost_visible':not g.get_editor_property('hidden')})
        r.update(extension_ar=ar,optical_state=self.optical_state(),physical_fingerprint=self.fingerprint(),
          extension_visibility={uid:not a.get_editor_property('hidden') for uid,a in s.items.items() if uid.startswith('x3_')},
          camera_clearance={'method':'conservative world-space mesh AABB, one-centimeter margin; splines excluded','intersected_meshes':getattr(self,'camera_intersections',[])},
          guard_material=s.items['x3_guard_pane'].static_mesh_component.get_material(0).get_path_name(),
          guard_geometry=u.snapshot(s.items)['x3_guard_pane'],
          warning_text=str(s.items['x3_neighbor_warning_text'].get_component_by_class(unreal.TextRenderComponent).get_editor_property('text')))
        return r
