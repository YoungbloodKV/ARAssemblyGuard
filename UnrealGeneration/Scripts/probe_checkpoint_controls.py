"""Exercise saved new environments without rebuilding or rendering them."""
import sys,importlib
from pathlib import Path
import unreal
sys.path.insert(0,str(Path(unreal.Paths.project_dir())/'Scripts'))
import checkpoint_environments as c
import checkpoint_reference as ref
importlib.reload(c);importlib.reload(ref)
results={}
def normalized(v):
    if isinstance(v,float):return round(v,4)
    if isinstance(v,dict):return {k:normalized(x) for k,x in v.items()}
    if isinstance(v,list):return [normalized(x) for x in v]
    return v
for kind in ['portable','industrial','avionics','gear']:
    e=c.open_existing(kind);rules=e.rules();base=e.measure();checks=[]
    assert ref.classify(base,rules)['answer']=='assembly_consistent'
    fast=next(uid for uid,d in e.parts.items() if d['kind']=='fastener')
    cable=next(iter(e.cables));wrong=next(p for p in e.ports if p not in e.cables[cable].values())
    moving=next(uid for uid,d in e.parts.items() if d['kind'] in ['module','strut'])
    scenarios={
      'missing_fastener':({'parts':{fast:{'present':False}}},'missing_fastener'),
      'wrong_endpoint':({'connections':{cable:{'destination':wrong}}},'wrong_endpoint'),
      'disconnection':({'connections':{cable:{'source_connected':False}}},'disconnected'),
      'misplacement_orientation':({'parts':{moving:{'offset':[12,0,0],'rotation':[0,18,0]}}},'orientation'),
      'simultaneous_faults':({'parts':{fast:{'present':False},moving:{'offset':[12,0,0]}},'connections':{cable:{'source_connected':False}}},'disconnected')}
    if kind=='gear':scenarios['missing_locking_pin']=({'parts':{'PIN_A':{'present':False}}},'missing_locking_pin')
    for name,(cfg,expected) in scenarios.items():
        e.apply(cfg);actual=ref.classify(e.measure(),rules)
        assert any(v['rule']==expected for v in actual['violations']),(name,actual)
        checks.append({'name':name,'configuration':cfg,'actual':actual,'passed':True,'rendered':False})
        e.reset();assert c.u.equivalent(e.nominal,c.u.snapshot(e.s.items))
    for lighting in ['low','shadow']:
        e.apply({'lighting':lighting});assert normalized(e.measure())==normalized(base)
        e.reset();assert normalized(e.measure())==normalized(base)
    if e.lamps:
        lamp=next(iter(e.lamps));frames=[]
        for t in [0,250,500,750,1000]:
            e.apply({'temporal_indicators':{lamp:'flash'},'timestamp_ms':t});frames.append(e.measure()['indicators'][lamp])
        assert frames==[True,True,False,False,True]
        e.apply({'parts':{moving:{'present':False}},'indicators':{lamp:True}})
        assert not e.measure()['indicators'][lamp]
    e.apply({'occlusion':True,'distraction':True,'ar_target':moving,'instruction':'INSPECT '+moving})
    assert not e.s.items['occluder'].get_editor_property('hidden')
    assert not e.s.items['ar_pointer'].get_editor_property('hidden')
    e.reset();assert normalized(e.measure())==normalized(base)
    # Save restored owned new map only, permitting the next map to open cleanly.
    e.s.save()
    results[kind]={'status':'passed','tests':checks,'lighting_preserves_parts_and_connections':True,
      'restore_passed':True,'temporal_actor_state_test':'passed_not_rendered' if e.lamps else 'not_applicable',
      'occlusion_distraction_ar_controls':'passed_not_rendered','preservation':c.preserve()}
    c.u.write(c.OUT/'control_probe.json',results)
e.s.view('Camera_front')
unreal.log('AAG CHECKPOINT CONTROL PROBE PASSED: four saved environments, no extra renders')
