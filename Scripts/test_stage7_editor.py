"""Actual editor tests: layer isolation, repeated seeded apply, actor upserts and restore."""
import sys,importlib,copy,traceback,gc
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import unreal,stage4_common as u,stage7_factory as f,stage7_geometry,stage7_refinement,stage7_runtime as rt,stage6cd_reference as ref
for m in [f,stage7_geometry,stage7_refinement,rt]:importlib.reload(m)

class Audit:
    def __init__(self):
        old=getattr(unreal,'_s7_runner',None)
        if old:
            assert not old.running
            if old.env:old.env.s.items={};old.env=None
        self.kinds=list(f.CAMERAS);self.index=0;self.rows=[];self.env=None;self.busy=False;self.running=True
        self.handle=unreal.register_slate_post_tick_callback(self.tick)
    def tick(self,dt):
        if self.busy:return
        self.busy=True
        try:
            kind=self.kinds[self.index];self.env=rt.Environment(kind);e=self.env
            ids=sorted(e.s.items);paths=sorted(a.get_path_name() for a in e.s.items.values())
            c=f.sample(kind,4,76001,routing_style='bundled');frame={'config':c,'camera':c['camera']}
            e.apply(frame);physical=ref.physical(e.measure());a=ref.rounded(e.extra_record());e.apply(frame);b=ref.rounded(e.extra_record());assert a==b,'Same seed changed geometry'
            layer_tests={}
            for layer in ['1','2','3','4']:
                alt=copy.deepcopy(frame);alt['config']['layers'][layer]=False;e.apply(alt);x=e.extra_record()
                assert x['layers'][layer]['visible_actors']==0,(kind,layer,x['layers'][layer])
                for other in ['1','2','3','4']:
                    if other!=layer:assert x['layers'][other]['visible_actors']==a['layers'][other]['visible_actors'],(kind,layer,other)
                if layer!='1':assert ref.physical(e.measure())==physical,'Visual layer changed physical equipment'
                layer_tests[layer]='passed'
            c2=f.sample(kind,4,76002,routing_style='bundled');e.apply({'config':c2,'camera':c2['camera']});different=e.extra_record()
            assert ref.rounded(different['rack_positions_cm'])!=a['rack_positions_cm']
            assert ref.rounded(different['spline_geometry'])!=a['spline_geometry']
            e.reset();assert u.equivalent(e.base,u.snapshot(e.s.items));assert e.measure()==e.base_extra;e.s.save();e.save_materials()
            e.s.items={};self.env=None;e=None;gc.collect()
            self.env=rt.Environment(kind);e=self.env;assert sorted(e.s.items)==ids;assert sorted(x.get_path_name() for x in e.s.items.values())==paths
            e.reset();e.s.save();e.save_materials();self.rows.append({'environment':kind,'actor_count':len(ids),'unique_actor_ids':len(set(ids)),'repeat_build_same_actor_paths':True,'same_seed_same_measured_geometry':True,'different_seed_changed_measured_positions_and_splines':True,'layers':layer_tests,'baseline_restored_and_saved':True})
            e.s.items={};self.env=None;e=None;self.index+=1
            u.write(rt.OUT/'editor_test_results.json',{'status':'running','environments':self.rows})
            if self.index==len(self.kinds):
                unreal.unregister_slate_post_tick_callback(self.handle);self.running=False
                u.write(rt.OUT/'editor_test_results.json',{'status':'passed','environments':self.rows,'preservation':rt.preserve()});unreal.log('STAGE7 EDITOR TESTS PASSED')
        except Exception:
            error=traceback.format_exc();unreal.unregister_slate_post_tick_callback(self.handle);self.running=False
            if self.env:
                try:self.env.reset();self.env.s.save();self.env.save_materials()
                except Exception:error+='\nRESTORE FAILED\n'+traceback.format_exc()
            u.write(rt.OUT/'editor_test_results.json',{'status':'failed','environments':self.rows,'error':error});unreal.log_error(error)
        finally:self.busy=False
unreal._s7_audit=Audit()
