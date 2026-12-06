"""Environment-specific dressing and real multi-mesh virtual component assemblies."""
import copy,math
import unreal
import stage4_common as u,stage5_aviation as av,stage7_geometry as geo
import complexity_scene as prior
import ar4_spec as spec
import ar4_pcb as pcb
OWNER='ARAssemblyGuard.Stage7.Complexity04.AR'

def clear_ghost(s,name,color,no_depth=False):
    path=spec.ASSETS+'/Materials/'+name;eal=unreal.EditorAssetLibrary;mel=unreal.MaterialEditingLibrary
    if eal.does_asset_exist(path):m=unreal.load_asset(path);assert eal.get_metadata_tag(m,'AAGOwner')==OWNER
    else:
        m=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,spec.ASSETS+'/Materials',unreal.Material,unreal.MaterialFactoryNew())
        eal.set_metadata_tag(m,'AAGOwner',OWNER);m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('two_sided',True)
        m.set_editor_property('disable_depth_test',no_depth)
        col=mel.create_material_expression(m,unreal.MaterialExpressionConstant3Vector);col.set_editor_property('constant',unreal.LinearColor(*(v*70 for v in color),1))
        opacity=mel.create_material_expression(m,unreal.MaterialExpressionConstant);opacity.set_editor_property('r',.22)
        mel.connect_material_property(col,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR);mel.connect_material_property(opacity,'',unreal.MaterialProperty.MP_OPACITY)
        mel.recompile_material(m);eal.save_loaded_asset(m)
    s.materials[name]=m

class Environment(prior.Environment):
    def __init__(self,kind):
        self.yready=False;spec.configure_paths()
        prior.BASE_OWNER='ARAssemblyGuard.Stage7.Complexity04.Base';prior.EXTRA_OWNER='ARAssemblyGuard.Stage7.Complexity04.Extensions'
        super().__init__(kind)
        s=self.s;s.owner=OWNER;self.before_used=set(s.used)
        clear_ghost(s,'M_AR4GhostCyan',(.02,.8,1));clear_ghost(s,'M_AR4GhostAmber',(1,.5,.03));clear_ghost(s,'M_AR4NoDepth',(.02,.8,1),True)
        self.virtual_sources=['A07','A08','H07_source'] if kind in ['industrial','avionics'] else ['TOP_BRACKET','PIN_A','PIN_B','HYD_BODY'] if kind=='gear' else ['G1','G2']
        self.source_actors={};self.virtual_nodes={}
        self.dressing(kind)
        if kind=='industrial':pcb.build(s);self.virtual_sources.append('PCB_U1')
        s.group('y4_virtual',parent='f7_layer4')
        for n in range(4):
            q='y4_v'+str(n);s.group(q,parent='y4_virtual');self.virtual_nodes[n]={}
            # Build every available source per independent slot; each configuration selects one.
            for source in self.virtual_sources:
                p=u.xyz(s.items[source].get_actor_location());root=q+'_'+source;s.group(root,p,q);nodes=[]
                for uid,a in list(s.items.items()):
                    if uid.startswith(('f7_','x3_','y4_')):continue
                    parent=a;belongs=False
                    while parent:
                        if parent==s.items[source]:belongs=True;break
                        parent=parent.get_attach_parent_actor()
                    if not belongs:continue
                    c=a.get_component_by_class(unreal.StaticMeshComponent)
                    if not c or not c.get_editor_property('static_mesh'):continue
                    clone=s.actor(root+'__'+uid,unreal.StaticMeshActor,u.xyz(a.get_actor_location()),u.rr(a.get_actor_rotation()),root)
                    clone.static_mesh_component.set_static_mesh(c.get_editor_property('static_mesh'))
                    clone.static_mesh_component.set_material(0,s.materials['GhostCyan']);clone.static_mesh_component.set_cast_shadow(False)
                    clone.set_actor_scale3d(a.get_actor_scale3d());nodes.append({'id':root+'__'+uid,'source_actor':uid,'baseline_cm':u.xyz(a.get_actor_location())})
                assert nodes,(source,'No actual source geometry cloned')
                self.virtual_nodes[n][source]={'root':root,'baseline_anchor_cm':p,'nodes':nodes}
            s.sign(q+'_legend','AR GEOMETRY',(0,-100,370),150,18,8,'Rubber',(100,240,255),q)
        no_depth=spec.ASSETS+'/Materials/M_GhostNoDepth'
        if not s.eal.does_asset_exist(no_depth):
            m=s.eal.duplicate_asset(s.materials['GhostCyan'].get_path_name(),no_depth);s.eal.set_metadata_tag(m,'AAGOwner',OWNER)
            m.set_editor_property('disable_depth_test',True);unreal.MaterialEditingLibrary.recompile_material(m);s.eal.save_loaded_asset(m)
        s.materials['GhostNoDepth']=unreal.load_asset(no_depth)
        assert s.eal.get_metadata_tag(s.materials['GhostNoDepth'],'AAGOwner')==OWNER
        self.yids=set(s.used)-self.before_used;s.used=self.before_used;s.owner=prior.BASE_OWNER
        for uid in ['y4_background','y4_foreground','y4_virtual']:s.show(uid,False)
        self.base=u.snapshot(s.items)
        if self.e:self.e.nominal=self.base
        self.ymats={uid:a.static_mesh_component.get_material(0) for uid,a in s.items.items() if uid.startswith('y4_') and isinstance(a,unreal.StaticMeshActor) and a.static_mesh_component.get_editor_property('static_mesh')}
        self.yready=True;self.base_extra=self.measure()
        # The saved map opens in the new environment-specific baseline, not the inherited workshop dressing.
        self.apply_extension(spec.sample(kind))
        self.base=u.snapshot(s.items);self.base_lights=self.light_state();self.base_curves=self.curve_state()
        self.optical_baseline=self.optical_state()
        self.pp_baseline=s.items['f7_camera'].get_component_by_class(unreal.CameraComponent).get_editor_property('post_process_settings')
        if self.e:self.e.nominal=self.base
        self.base_extra=self.measure();self.save()
        u.write(spec.OUT/(kind+'_AR_inventory.json'),{'level':self.level,'source_components':self.virtual_sources,
          'virtual_meshes_per_slot':{k:len(v['nodes']) for k,v in self.virtual_nodes[0].items()},
          'new_actor_ids':sorted(self.yids),'actor_count':len(s.items),'actual_geometry':'Source StaticMesh geometry cloned into independent virtual actors; no generated replacement images.'})

    def dressing(self,kind):
        s=self.s;s.group('y4_background',parent='f7_layer2');s.group('y4_foreground',parent='f7_layer3');p='y4_background'
        if kind in ['industrial','avionics']:
            # One service cabinet, one parts bench and conduit bank: no repeated AUX racks.
            s.mesh('y4_service_cabinet',(-330,110,150),(130,90,300),'MachineTan',parent=p)
            for x in [-365,-295]:s.mesh('y4_cabinet_door'+str(x),(x,62,150),(65,4,282),'Panel',parent=p)
            s.sign('y4_cabinet_tag','SERVICE CABINET E2',(-330,57,275),120,18,7,'Rubber',parent=p)
            s.mesh('y4_bench',(295,10,95),(200,110,8),'MachineBlue',parent=p)
            for x in [215,375]:s.mesh('y4_benchleg'+str(x),(x,10,45),(8,90,100),'Rim',parent=p)
            for n in range(3):
                x=250+n*48;s.mesh('y4_spare'+str(n),(x,-10,119),(42+3*n,38,38),'Panel',parent=p)
                s.sign('y4_spare_tag'+str(n),'SP-'+str(n+1),(x,-31,124),38,10,5,'Rubber',parent=p)
                av.cylinder(s,'y4_spare_socket'+str(n),(x,-33,109),10,4,'Rim',p)
            for n in range(4):av.line(s,'y4_conduit'+str(n),(170+n*12,165,20),(170+n*12,165,390),5,'Rim',p)
        elif kind=='gear':
            # Hydraulic service bay: trolley, cylinder, spare hub and floor work zone.
            s.mesh('y4_trolley',(290,15,90),(170,100,10),'MachineBlue',parent=p)
            for x in [225,355]:
                s.mesh('y4_trolleyleg'+str(x),(x,15,40),(8,85,95),'Rim',parent=p)
                av.cylinder(s,'y4_trolleywheel'+str(x),(x,-25,15),26,9,'Rubber',p)
            av.cylinder(s,'y4_sparehub',(280,0,123),65,35,'XMetal',p)
            av.line(s,'y4_hydraulic',(-270,35,20),(-270,35,240),32,'MachineTan',p)
            av.line(s,'y4_jackrod',(-270,35,220),(-270,35,300),12,'Rim',p)
            for x in [-220,220]:s.mesh('y4_floorstripe'+str(x),(x,-80,-.5),(5,520,1),'WireOchre',parent=p)
            s.sign('y4_baytag','MECHANICAL SERVICE BAY',(0,230,420),600,30,16,'Rubber',parent=p)
        else:
            # Instrument lab / cockpit inspection cradle: console wings, seat and glazing.
            for x in [-300,300]:
                s.mesh('y4_sideconsole'+str(x),(x,30,85),(135,180,170),'Panel',parent=p)
                s.mesh('y4_consolelid'+str(x),(x,30,175),(140,190,10),'XMetal',parent=p)
                for n in range(4):av.cylinder(s,'y4_auxknob_%s_%s'%(x,n),(x-40+n*25,-62,140),12,8,'Rubber',p)
            s.mesh('y4_seatback',(-280,150,125),(100,25,145),'Rubber',parent=p)
            s.mesh('y4_seatpad',(-280,110,65),(100,95,25),'Rubber',parent=p)
            s.mesh('y4_window',(0,190,330),(550,4,170),'XGlass',parent=p)
            for x in [-280,280]:s.mesh('y4_windowedge'+str(x),(x,185,330),(8,10,180),'Rim',parent=p)
            s.sign('y4_labtag','INSTRUMENT INSPECTION LAB',(0,230,430),650,30,15,'Rubber',parent=p)
        s.group('y4_foretool',(110,-150,220),'y4_foreground')
        av.line(s,'y4_wrench',(85,-150,190),(125,-150,260),8,'Rim','y4_foretool')
        s.mesh('y4_wrenchhead',(132,-150,272),(32,8,25),'Rim',r=(0,0,-30),parent='y4_foretool')

    def save(self):
        if self.yready:assert {uid for uid,a in self.s.items.items() if OWNER in [str(t) for t in a.tags]}==self.yids
        super().save()
    def reset(self):
        super().reset()
        if self.yready:
            for uid,m in self.ymats.items():self.s.items[uid].static_mesh_component.set_material(0,m)
    def apply_extension(self,cfg):
        super().apply_extension(cfg);s=self.s
        s.show('f7_layer2',False);s.show('f7_layer3',False);s.show('x3_background',False)
        s.show('x3_tool',False);s.show('x3_guard',cfg['cover']!='none');s.show('x3_guard_second',cfg['cover']=='overlap')
        s.show('y4_background',cfg['environment_background']);s.show('y4_foreground',cfg['environment_foreground'])
        if cfg.get('seeded_layout'):
            d=cfg['seeded_layout'];s.items['y4_background'].set_actor_location(unreal.Vector(*d['offset_cm']),False,False)
            candidates=['y4_service_cabinet','y4_bench','y4_trolley','y4_sideconsole-300','y4_sideconsole300']
            for uid in candidates:
                if uid in s.items:s.items[uid].static_mesh_component.set_material(0,s.materials[d['surface']])
            for uid in ['y4_hydraulic','y4_jackrod','y4_spare2','y4_spare_tag2','y4_spare_socket2']:
                if uid in s.items:s.show(uid,cfg['environment_background'] and d['secondary_present'])
        s.show('y4_virtual',False)
        if self.kind=='industrial':
            pcb.apply(s,cfg)
            if cfg.get('pcb_active') and cfg.get('pcb_geometry_revision',1)>=2:
                for uid in s.items:
                    if uid.startswith('y4_spare'):s.show(uid,False)
                a=s.items['x3_inspection'];a.set_actor_location(unreal.Vector(320,-120,460),False,False)
                a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a.get_actor_location(),unreal.Vector(300,0,110)),False)
                lc=a.get_component_by_class(unreal.RectLightComponent);lc.set_intensity(100000);lc.set_editor_property('source_width',120);lc.set_editor_property('source_height',120)
        for n,v in enumerate(cfg['virtual']):
            assert n<4 and v['source'] in self.virtual_sources
            q='y4_v'+str(n);source=v['source'];info=self.virtual_nodes[n][source];s.show(info['root'],True);s.show(q+'_legend',True)
            anchor=s.items[source].get_actor_location() if v['tracking']=='physical_anchor' else unreal.Vector(*info['baseline_anchor_cm'])
            offset=unreal.Vector(*v['translation_cm'])
            if v.get('camera_drift_per_cm'):offset+=unreal.Vector(cfg['camera']['position'][0]*v['camera_drift_per_cm'],0,0)
            root=s.items[info['root']];root.set_actor_location(anchor+offset,False,False)
            root.set_actor_rotation(unreal.Rotator(pitch=v['rotation'][0],yaw=v['rotation'][1],roll=v['rotation'][2]),False)
            root.set_actor_scale3d(unreal.Vector(*v['scale']))
            material='GhostNoDepth' if not v['depth_test'] else 'GhostAmber' if v['color']=='amber' else 'GhostCyan'
            if v.get('material_profile')=='clear_ghost_v2':material='M_AR4NoDepth' if not v['depth_test'] else 'M_AR4GhostAmber' if v['color']=='amber' else 'M_AR4GhostCyan'
            for node in info['nodes']:
                a=s.items[node['id']];a.static_mesh_component.set_material(0,s.materials[material])
                if v['exploded']:
                    uid=node['source_actor'];distance=-95 if '_F' in uid else -65 if '_J' in uid else -35 if any(k in uid for k in ['face','handle','label']) else 25
                    a.set_actor_location(a.get_actor_location()+unreal.Vector(0,distance,0),False,False)
            label=anchor+unreal.Vector(0,-120,80+n*26);s.items[q+'_legend'].set_actor_location(label,False,False)
            s.text_value(q+'_legend_text',v.get('instruction','VIRTUAL '+source))
        self.apply_dof(cfg.get('dof',{}));self.camera_clearance()
    def measure(self):
        r=super().measure()
        if self.yready and self.kind=='industrial':r['extension_physical']['pcb']=pcb.measure(self.s,u) if not self.s.items['PCB'].get_editor_property('hidden') else {}
        return r
    def apply_dof(self,cfg):
        comp=self.s.items['f7_camera'].get_component_by_class(unreal.CameraComponent);pp=comp.get_editor_property('post_process_settings')
        cam=self.current_extension['camera'];focus=math.dist(cam['position'],cam['target'])
        for k,v in {'override_depth_of_field_focal_distance':True,'depth_of_field_focal_distance':cfg.get('focus_cm',focus),
                    'override_depth_of_field_fstop':True,'depth_of_field_fstop':cfg.get('fstop',22.),
                    'override_depth_of_field_sensor_width':True,'depth_of_field_sensor_width':36.}.items():pp.set_editor_property(k,v)
        comp.set_editor_property('post_process_settings',pp)
    def camera_record(self):
        r=super().camera_record()
        if self.yready:
            pp=self.s.items['f7_camera'].get_component_by_class(unreal.CameraComponent).get_editor_property('post_process_settings')
            r['dof']={k:pp.get_editor_property(k) for k in ['depth_of_field_focal_distance','depth_of_field_fstop','depth_of_field_sensor_width']}
            r['focal_length_36mm_equivalent']=18/math.tan(math.radians(r['fov']/2))
        return r
    def extra_record(self):
        r=super().extra_record()
        if not self.yready:return r
        s=self.s;virtual=[]
        for n,v in enumerate(self.current_extension['virtual'] if self.current_extension else []):
            info=self.virtual_nodes[n][v['source']];a=s.items[info['root']];target=s.items[v['source']]
            nodes=[{'source_actor':x['source_actor'],'position_cm':u.xyz(s.items[x['id']].get_actor_location()),'physical_position_cm':u.xyz(s.items[x['source_actor']].get_actor_location()),
                    'rotation':u.rr(s.items[x['id']].get_actor_rotation()),'scale':u.xyz(s.items[x['id']].get_actor_scale3d()),
                    'mesh':s.items[x['id']].static_mesh_component.get_editor_property('static_mesh').get_path_name()} for x in info['nodes']]
            material=s.items[info['nodes'][0]['id']].static_mesh_component.get_material(0)
            expected=unreal.Vector(0,0,3) if v['source'].startswith('PCB_') else unreal.Vector(0,-5,0)
            virtual.append({'source_component':v['source'],'visible':not a.get_editor_property('hidden'),'anchor_cm':u.xyz(a.get_actor_location()),
                'physical_anchor_cm':u.xyz(target.get_actor_location()),'rotation_degrees':u.rr(a.get_actor_rotation()),'scale':u.xyz(a.get_actor_scale3d()),
                'translation_from_physical_cm':u.xyz(a.get_actor_location()-target.get_actor_location()),
                'registration_error_cm':float((a.get_actor_location()-target.get_actor_location()-expected).length()),'expected_offset_cm':u.xyz(expected),
                'virtual_up':u.xyz(a.get_actor_up_vector()),'physical_up':u.xyz(target.get_actor_up_vector()),
                'virtual_forward':u.xyz(a.get_actor_forward_vector()),'physical_forward':u.xyz(target.get_actor_forward_vector()),
                'physical_scale':u.xyz(target.get_actor_scale3d()),
                'depth_test_enabled':not material.get_editor_property('disable_depth_test'),'mesh_count':len(nodes),'nodes':nodes,
                'instruction':str(s.items['y4_v'+str(n)+'_legend_text'].get_component_by_class(unreal.TextRenderComponent).get_editor_property('text'))})
        r['virtual_geometry']=virtual;r['ar_present']=bool(virtual);r['ar_type']='multi_mesh_3D_geometry' if virtual else 'none'
        r['environment_specific_background']=self.kind
        r['visible_decorative_crossing_cables']=sum(not a.get_editor_property('hidden') for uid,a in s.items.items() if uid.startswith(('f7_frontwire','f7_decor')))
        r['visible_aux_racks']=sum(not s.items['f7_rack'+str(n)].get_editor_property('hidden') for n in range(4))
        r['background_root_cm']=u.xyz(s.items['y4_background'].get_actor_location())
        r['background_materials']={uid:s.items[uid].static_mesh_component.get_material(0).get_path_name() for uid in ['y4_service_cabinet','y4_trolley','y4_sideconsole-300'] if uid in s.items}
        r['foreground_visible']=not s.items['y4_foreground'].get_editor_property('hidden')
        return r
