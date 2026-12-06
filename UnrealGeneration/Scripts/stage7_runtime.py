"""Actual editor rendering on isolated Stage7 levels; four measurable scene layers."""
import copy,hashlib,json,time,traceback
from pathlib import Path
import unreal
import stage4_common as u
import stage5_aviation as av
import stage5_spec as spec
import checkpoint_environments as cp
import stage6_runtime as old
import stage7_factory as factory
import stage7_geometry as geo
import stage7_refinement as refinement
import stage7_cache

OUT=u.ROOT/'Saved/ARAssemblyGuard/Stage7'/factory.OUTPUT_REVISION
DATA=u.ROOT/'Dataset/Stage6E'/factory.OUTPUT_REVISION
SOURCES={'industrial':'/Game/ARAssemblyGuard/Stage6B/industrial_Working','avionics':'/Game/ARAssemblyGuard/Stage6B/avionics_Working',
         'aviation':'/Game/ARAssemblyGuard/Stage6D/aviation_Working','gear':'/Game/ARAssemblyGuard/Stage6C/gear_Working'}

def preserve():
    before=u.read(OUT/'protected_before.json')
    exceptions=u.read(OUT/'resume_preservation_exception.json') if (OUT/'resume_preservation_exception.json').exists() else {}
    bad=[p for p,h in before.items() if not (u.ROOT/p).exists() or u.sha(u.ROOT/p)!=exceptions.get('files',{}).get(p,{}).get('resume_sha256',h)]
    if bad:raise RuntimeError('Protected previous file changed: '+str(bad))
    prior=u.read(OUT/'protected_revision01.json')
    assert all(u.sha(u.ROOT/p)==h for p,h in prior.items()),'Revision01 changed'
    return {'checked':len(before),'all_byte_identical_to_initial_checkpoint':not exceptions,
        'all_byte_identical_since_resume':True,'checkpoint_exceptions':exceptions.get('files',{})}

class Environment:
    def __init__(self,kind):
        self.kind=kind;self.e=None;self.slots={};self.base=None
        self.level=geo.ASSETS+'/'+kind+'_Complexity'
        unreal.EditorAssetLibrary.make_directory(geo.ASSETS)
        self.s=u.Scene(self.level,geo.OWNER,SOURCES[kind]);s=self.s
        for key in ['Panel','Rubber','Rim','Dial','Engraving','Needle','AR','Mirror','GlareEmitter']:
            s.materials[key]=unreal.load_asset('/Game/ARAssemblyGuard/Stage5A/Materials/MI_'+key)
        s.materials['Labels']=unreal.load_asset('/Game/ARAssemblyGuard/Stage5A/Materials/M_Text')
        geo.materials(s)
        if kind=='aviation':
            for uid in spec.LAMPS:
                path=geo.ASSETS+'/Materials/MI_'+uid
                if not s.eal.does_asset_exist(path):
                    m=s.eal.duplicate_asset('/Game/ARAssemblyGuard/Stage5A/Materials/MI_'+uid,path);s.eal.set_metadata_tag(m,'AAGOwner',geo.OWNER)
                else:m=unreal.load_asset(path)
                assert s.eal.get_metadata_tag(m,'AAGOwner')==geo.OWNER
                s.materials[uid]=m;s.items[uid+'_lens'].static_mesh_component.set_material(0,m)
            av.configure(s,spec.BASE)
        else:
            d=u.read(cp.OUT/kind/'inventory.json');self.e=cp.Environment.__new__(cp.Environment)
            self.e.kind=kind;self.e.s=s;self.e.parts=d['parts'];self.e.ports=d['ports'];self.e.lamps=d['lamps'];self.e.cables=d['rules']['required_connections']
            for uid,p in d['parts'].items():
                if p['kind']=='module':
                    rack='R1' if uid[0]=='A' else 'R2';self.slots[rack+'-S'+uid[1:]]={'required_module':uid,'position':p['baseline_position_cm'],'rack':rack}
        self.default=factory.sample(kind,2,71000,equipment=spec.BASE if kind=='aviation' else {},camera=factory.CAMERAS[kind],layers={'3':False,'4':False})
        u.write(OUT/'build_progress.json',{'environment':kind,'phase':'building_dense_geometry'})
        geo.build(s,kind,self.default,self.e.cables if self.e else {})
        refinement.build(s,kind)
        # Existing equipment is attached in place. Its meshes, IDs and native controls are retained.
        excluded=('f7_','s6_','Camera_','ar_','occluder','distraction','floor','wall','back_wall','notice','key','fill','ambient','inspection','glare','bulkhead','rib_')
        for uid,a in s.items.items():
            if uid.startswith(excluded) or a.get_attach_parent_actor():continue
            if isinstance(a,unreal.CameraActor) or isinstance(a,unreal.Light):continue
            rule=unreal.AttachmentRule.KEEP_WORLD;a.attach_to_actor(s.items['f7_layer1'],'',rule,rule,rule,False)
        for uid in ['s6_background','s6_overlap','s6_aux_claim','s6_ar0','s6_ar1','ar_marker','ar_text','occluder','distraction']:
            if uid in s.items:s.show(uid,False)
        self.default['routing_style']='bundled';self.default['geometry_revision']=2
        self.layout(self.default)
        self.route_primary(True)
        self.base=u.snapshot(s.items)
        if self.e:self.e.nominal=self.base
        self.base_curves=self.curve_state()
        self.base_lights=self.light_state()
        self.mats={uid:a.get_component_by_class(unreal.StaticMeshComponent).get_material(0) for uid,a in s.items.items()
                   if uid.startswith('f7_') and a.get_component_by_class(unreal.StaticMeshComponent)}
        self.base_extra=self.measure();self.s.save();self.save_materials()
        u.write(OUT/(kind+'_setup.json'),{'level':self.level,'source':SOURCES[kind],'actor_count':len(s.items),
            'unique_actor_paths':len({a.get_path_name() for a in s.items.values()}),'owned_actor_ids':sorted(s.used),
            'baseline_measured':self.base_extra,'preservation':preserve()})
        u.write(OUT/'build_progress.json',{'environment':kind,'phase':'built_and_saved','actor_count':len(s.items)})

    def save_materials(self):
        if self.kind=='aviation':
            for uid in spec.LAMPS:
                assert self.s.eal.get_metadata_tag(self.s.materials[uid],'AAGOwner')==geo.OWNER
                assert self.s.eal.save_loaded_asset(self.s.materials[uid])

    def curve_state(self):
        out={}
        for uid,a in self.s.items.items():
            c=a.get_component_by_class(unreal.SplineMeshComponent)
            if c:out[uid]={'start':u.xyz(c.get_start_position()),'end':u.xyz(c.get_end_position()),
                'start_tangent':u.xyz(c.get_start_tangent()),'end_tangent':u.xyz(c.get_end_tangent()),
                'start_scale':[c.get_start_scale().x,c.get_start_scale().y],'end_scale':[c.get_end_scale().x,c.get_end_scale().y],
                'material':c.get_material(0).get_path_name(),'visible':not a.get_editor_property('hidden')}
        return out

    def light_state(self):
        out={}
        for uid,a in self.s.items.items():
            c=a.get_component_by_class(unreal.RectLightComponent)
            if c:out[uid]={'lumens':float(c.get_editor_property('intensity')),'temperature':float(c.get_editor_property('temperature'))}
        return out

    def reset(self):
        if self.kind=='aviation':av.configure(self.s,spec.BASE)
        elif self.e:self.e.reset()
        u.restore(self.s.items,self.base)
        for uid,d in self.base_curves.items():
            c=self.s.items[uid].get_component_by_class(unreal.SplineMeshComponent)
            c.set_start_scale(unreal.Vector2D(*d['start_scale']),False);c.set_end_scale(unreal.Vector2D(*d['end_scale']),False)
            c.set_start_and_end(unreal.Vector(*d['start']),unreal.Vector(*d['start_tangent']),unreal.Vector(*d['end']),unreal.Vector(*d['end_tangent']),True)
        for uid,m in self.mats.items():self.s.items[uid].get_component_by_class(unreal.StaticMeshComponent).set_material(0,m)
        for uid,d in self.base_lights.items():
            c=self.s.items[uid].get_component_by_class(unreal.RectLightComponent);c.set_intensity(d['lumens']);c.set_temperature(d['temperature'])
        self.current=copy.deepcopy(self.default)

    def layout(self,c):
        s=self.s;self.current=copy.deepcopy(c)
        for n in [2,3,4]:s.show('f7_layer'+str(n),c['layers'][str(n)])
        for n,r in enumerate(c['racks']):
            a=s.items['f7_rack'+str(n)];a.set_actor_location(unreal.Vector(*r['position']),False,False);a.set_actor_rotation(unreal.Rotator(yaw=r['yaw']),False)
            s.items['f7_rack'+str(n)+'_back'].static_mesh_component.set_material(0,s.materials[r['variant']])
            for j in range(6):s.items['f7_rack'+str(n)+'_unit'+str(j)].static_mesh_component.set_material(0,s.materials[r['variant']])
            s.show('f7_rack'+str(n),c['layers']['2'] and n in c.get('object_selection',{}).get('racks',[0,1,2,3]))
        for n in range(2):
            selected=c['layers']['2'] and n in c.get('object_selection',{}).get('machines',[0,1])
            s.show('f7_machine'+str(n),selected)
            wheel=selected and c.get('object_selection',{}).get('spare_wheels',[True,True])[n]
            s.show('f7_sparewheel'+str(n),wheel);s.show('f7_sparehub'+str(n),wheel)
        for n,d in enumerate(c['decorative_cables']):
            geo.curve(s,'f7_decor'+str(n),d['points'],d['diameter'],d['material'],'f7_layer2',False)
            s.show('f7_decor'+str(n),c['layers']['2'] and d['enabled'])
        for n in range(8):s.show('f7_frontwire'+str(n),c['layers']['3'] and n<c['foreground_cable_count'])
        s.items['f7_foreground'].set_actor_location(unreal.Vector(*c['foreground_shift']),False,False)
        for n in range(3):s.show('f7_cover'+str(n),False)
        for n,b in enumerate(c['blocks']):
            q='f7_cover'+str(n);s.show(q,c['layers']['3']);s.items[q+'_body'].set_actor_location(unreal.Vector(*b['position']),False,False)
            s.items[q+'_body'].set_actor_scale3d(unreal.Vector(*(x/100 for x in b['size'])))
            s.items[q+'_text'].set_actor_location(unreal.Vector(b['position'][0],b['position'][1]-b['size'][1]/2-2,b['position'][2]),False,False)
        for n in range(4):s.show('f7_ar'+str(n),False)
        if c['layers']['4']:
            for n,o in enumerate(c['ar']):geo.set_overlay(s,n,o)
        for uid,mult in [('f7_overhead',1),('f7_rimlight',.6)]:
            lc=s.items[uid].get_component_by_class(unreal.RectLightComponent)
            illumination_factor=.05 if c['equipment'].get('lighting')=='low' else 1.
            lc.set_intensity(c['lighting']['background_lumens']*mult*illumination_factor if c['layers']['2'] else 0)
            lc.set_temperature(c['lighting']['temperature'])
        refinement.layout(s,self.kind,c)

    def route_primary(self,enabled):
        if not self.e:return
        s=self.s
        for n,(uid,c) in enumerate(self.e.cables.items()):
            a=u.xyz(s.items[uid+'_source'].get_actor_location());b=u.xyz(s.items[uid+'_destination'].get_actor_location());y=min(a[1],b[1])-25-(n%3)*6
            pts=[a,[a[0]*.65+b[0]*.35,y,a[2]-28],[a[0]*.35+b[0]*.65,y,b[2]-28],b]
            mat='WireBlack' if uid=='HOSE_1' else 'WireBlue' if uid=='HOSE_2' else ('WireOchre' if n%3 else 'WireBlue')
            geo.curve(s,'f7_main_'+uid,pts,2.8 if self.kind=='gear' else 2.2,mat,'f7_layer1',False)
            s.show('f7_main_'+uid,enabled)
            for j in range(5):s.show(uid+'_seg'+str(j),not enabled)

    def apply(self,f):
        self.reset();c=f['config'];s=self.s
        if self.e:self.e.apply(c['equipment'])
        else:av.configure(s,c['equipment'])
        self.layout(c);self.route_primary(c['primary_cable_upgrade'])
        if not c['layers']['1']:s.show('f7_layer1',False)
        cam=f['camera'];a=s.items['f7_camera'];a.set_actor_location(unreal.Vector(*cam['position']),False,False)
        a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(a.get_actor_location(),unreal.Vector(*cam['target'])),False)
        a.get_component_by_class(unreal.CameraComponent).set_field_of_view(cam['fov'])

    def measure(self):
        s=self.s;r=av.measured_state(s) if self.kind=='aviation' else self.e.measure()
        if self.e:
            r['slots']=self.slots;r['orientation_markers']={d['required_module']:u.xyz(s.items['s6_top_'+d['required_module']].get_actor_up_vector()) for d in self.slots.values()}
        if self.kind=='gear':
            r['alignment']={'component':'HYD_BODY','center_marker_cm':u.xyz(s.items['cd_hyd_witness'].get_actor_location()),'reference_cm':u.xyz(s.items['cd_zero'].get_actor_location()),'tolerance_cm':5}
            r['orientation']={'TOP_BRACKET':u.xyz(s.items['cd_top_triangle'].get_actor_up_vector())}
        r['scene_lighting']=self.light_state()
        return r

    def camera_record(self):
        a=self.s.items['f7_camera'];c=a.get_component_by_class(unreal.CameraComponent)
        return {'location':u.xyz(a.get_actor_location()),'rotation':list(u.rr(a.get_actor_rotation())),
            'forward':u.xyz(a.get_actor_forward_vector()),'right':u.xyz(a.get_actor_right_vector()),'up':u.xyz(a.get_actor_up_vector()),
            'fov':c.get_editor_property('field_of_view'),'resolution':[1600,900],'exposure':c.get_editor_property('post_process_settings').get_editor_property('auto_exposure_bias')}

    def extra_record(self):
        s=self.s;layers={str(n):{'enabled':not s.items['f7_layer'+str(n)].get_editor_property('hidden'),'visible_actors':0,'total_actors':0} for n in range(1,5)}
        for uid,a in s.items.items():
            p=a
            while p:
                lid=next((str(n) for n in range(1,5) if p==s.items['f7_layer'+str(n)]),None)
                if lid:
                    layers[lid]['total_actors']+=1;layers[lid]['visible_actors']+=not a.get_editor_property('hidden');break
                p=p.get_attach_parent_actor()
        overlays=[]
        for n,c in enumerate(self.current['ar']):
            q='f7_ar'+str(n);head=s.items[q+'_head'];tip=head.get_actor_location()+head.get_actor_up_vector()*6
            anchor=tip-unreal.Vector(*c.get('tip_offset_cm',[43,-65,0]));targets=list(self.e.parts) if self.e else list(spec.LAMPS)
            distances={uid:(anchor-s.items[uid].get_actor_location()).length() for uid in targets};nearest=min(distances,key=distances.get)
            overlays.append({'text':str(s.items[q+'_banner_text'].get_component_by_class(unreal.TextRenderComponent).get_editor_property('text')),
                'actual_target':nearest if distances[nearest]<2 else None,'tip_cm':u.xyz(tip),'reconstructed_anchor_cm':u.xyz(anchor),
                'ghost_visible':not s.items[q+'_ghost'].get_editor_property('hidden'),'ghost_position_cm':u.xyz(s.items[q+'_ghost'].get_actor_location()),
                'ghost_material':s.items[q+'_ghost'].static_mesh_component.get_material(0).get_path_name(),'enabled':not s.items[q].get_editor_property('hidden')})
        return {'layers':layers,'spline_geometry':self.curve_state(),'overlays':overlays,
            'rack_positions_cm':{str(n):u.xyz(s.items['f7_rack'+str(n)].get_actor_location()) for n in range(4)},
            'rack_materials':{str(n):s.items['f7_rack'+str(n)+'_back'].static_mesh_component.get_material(0).get_path_name() for n in range(4)},
            'visible_surrounding_objects':{uid:not s.items[uid].get_editor_property('hidden') for uid in ['f7_rack'+str(n) for n in range(4)]+['f7_machine'+str(n) for n in range(2)]+['f7_sparewheel'+str(n) for n in range(2)]},
            'occluders':[u.snapshot(s.items)['f7_cover'+str(n)+'_body'] for n in range(3) if not s.items['f7_cover'+str(n)].get_editor_property('hidden')],
            'decorative_connection_policy':'f7_decor/frontwire/coils and AUX sockets are not members of the measured primary connection graph'}

class Runner:
    def __init__(self,phase,only=None):
        self.phase_name=phase;self.running=True;self.busy=False;self.handle=None;self.env=None;self.task=None;self.index=0;self.phase='apply'
        self.todo=[];self.frames=sorted(factory.frames(phase),key=lambda f:f['environment'])
        if only:self.frames=[f for f in self.frames if f['family'] in only]
        (DATA/'images').mkdir(parents=True,exist_ok=True);(OUT/'records').mkdir(parents=True,exist_ok=True)
        for f in self.frames:
            p=OUT/'records'/(f['family']+'.json');image=DATA/'images'/factory.image_name(f)
            if stage7_cache.valid(f,p,image):continue
            if (DATA/'published.json').exists() and image.exists():raise RuntimeError('Published image differs: use a new revision or a new frame key')
            self.todo.append(f)
        if not self.todo:self.finish();return
        self.env=Environment(self.todo[0]['environment'])
        self.handle=unreal.register_slate_post_tick_callback(self.tick)
    def tick(self,dt):
        if self.busy or not self.running:return
        self.busy=True
        try:self.step()
        except Exception:
            error=traceback.format_exc();self.running=False
            if self.handle:unreal.unregister_slate_post_tick_callback(self.handle)
            try:
                if self.env:self.env.reset();self.env.s.save();self.env.save_materials()
            except Exception:error+='\nRESTORE ERROR\n'+traceback.format_exc()
            u.write(OUT/(self.phase_name+'_execution.json'),{'status':'failed','error':error,'index':self.index});unreal.log_error(error)
        finally:self.busy=False
    def step(self):
        f=self.todo[self.index]
        if self.phase=='apply':
            if self.env.kind!=f['environment']:
                self.env.reset();self.env.s.save();self.env.save_materials();self.env.s.items={};self.env=None
                self.env=Environment(f['environment'])
            self.env.apply(f);self.env.s.view('f7_camera');unreal.AutomationLibrary.finish_loading_before_screenshot()
            self.active=u.snapshot(self.env.s.items);self.measured=self.env.measure();self.extra=self.env.extra_record()
            self.since=time.monotonic();self.ticks=0;self.phase='settle'
        elif self.phase=='settle':
            self.ticks+=1
            if self.ticks<150 or time.monotonic()-self.since<8:return
            assert u.equivalent(self.active,u.snapshot(self.env.s.items)) and self.measured==self.env.measure()
            self.file=DATA/'images'/factory.image_name(f);self.previous=self.file.stat().st_mtime_ns if self.file.exists() else None
            p=OUT/'render_budget.json';b=u.read(p) if p.exists() else {'initial_budget':40,'flexible_user_authorized':True,'attempts':[]}
            b['attempts'].append({'frame':f['family'],'phase':self.phase_name,'attempt':len(b['attempts'])+1});u.write(p,b)
            self.task=unreal.AutomationLibrary.take_high_res_screenshot(1600,900,str(self.file),camera=self.env.s.items['f7_camera'],delay=2.)
            assert self.task;self.since=time.monotonic();self.last=None;self.stable=0;self.phase='capture'
        else:
            if time.monotonic()-self.since>180:raise RuntimeError('Screenshot timed out')
            if not self.task.is_task_done() or not self.file.exists():return
            st=self.file.stat();stamp=(st.st_mtime_ns,st.st_size)
            if st.st_mtime_ns==self.previous:return
            self.stable=self.stable+1 if stamp==self.last else 0;self.last=stamp
            if self.stable<3:return
            assert u.equivalent(self.active,u.snapshot(self.env.s.items)) and self.measured==self.env.measure()
            assert self.extra==self.env.extra_record(),'Spline or layer state changed during capture'
            r={'definition_sha256':factory.digest(f),'image':str(self.file),'png':u.check_png(self.file),
                'execution':'actual_Unreal_5.6.1','sampled_configuration':f,'physical_state':self.measured,'camera':self.env.camera_record(),'extra':self.extra}
            self.env.reset();assert u.equivalent(self.env.base,u.snapshot(self.env.s.items));assert self.env.measure()==self.env.base_extra
            assert self.env.curve_state()==self.env.base_curves
            r['state_restored']=True;u.write(OUT/'records'/(f['family']+'.json'),r);self.index+=1;self.phase='apply'
            u.write(OUT/(self.phase_name+'_execution.json'),{'status':'running','completed':self.index,'planned_new':len(self.todo),'last_frame':f['family']})
            if self.index==len(self.todo):self.finish()
    def finish(self):
        if self.handle:unreal.unregister_slate_post_tick_callback(self.handle)
        if self.env:self.env.reset();self.env.s.save();self.env.save_materials()
        self.running=False;u.write(OUT/(self.phase_name+'_execution.json'),{'status':'captures_complete_pending_visual_review','new_captures':len(self.todo),'frame_definitions':len(self.frames),'preservation':preserve()})
        unreal.log('STAGE7 '+self.phase_name+' CAPTURES COMPLETE; direct visual validation required.')

def run(phase='proof',only=None):
    if phase not in ['proof','batch']:raise ValueError(phase)
    if phase=='batch':
        proof=u.read(OUT/'visual_complexity_gate.json');assert proof['passed'] and len(proof['demonstrations'])==6
        for d in proof['demonstrations']:assert u.sha(d['image'])==d['sha256']
    previous=getattr(unreal,'_s7_runner',None)
    if previous:
        if previous.running:raise RuntimeError('Factory already running')
        if previous.env:previous.env.s.items={};previous.env=None
    old.release();preserve()
    u.write(OUT/'sampled_plan.json',factory.FRAMES)
    try:unreal._s7_runner=Runner(phase,only)
    except Exception:
        u.write(OUT/(phase+'_execution.json'),{'status':'setup_failed','error':traceback.format_exc()});raise
