"""Bounded proof-first extension. New images are never inherited as validated."""
import copy
import complexity_registry as r
from stage7_factory import overlay,digest
import stage5_spec as av
FRAMES={};TASKS=[]
def frame(name,kind,seed=83001,phase='batch',**kw):
    c=r.sample(kind,seed,**kw);key='x_'+digest({'name':name,'configuration':c})[:20]
    FRAMES[name]={'key':key,'name':name,'configuration':c,'phase':phase};return name
def task(name,images,question,rule,scope,rules='',timestamps=None,group=None):
    t={'task_id':'x_'+digest('task:'+name)[:20],'family':name,'frames':images,'question':question,
       'rule':rule,'scope':scope,'fictional_rules':rules,'group':group or name,'validation_status':'pending'}
    if timestamps is not None:t['timestamps_ms']=timestamps
    TASKS.append(t)

for kind in ['industrial','gear']:
    frame(kind+'_front',kind,phase='proof',dimensions={'spatial_perspective':1,'background_distraction':2})
frame('industrial_storage','industrial',background='storage',phase='proof',dimensions={'background_distraction':3,'similar_object_discrimination':2})
frame('industrial_neighbor','industrial',background='neighbor_fault',camera_override={'position':[0,-850,310],'target':[0,10,220],'fov':65},dimensions={'logical':2,'background_distraction':3})
frame('industrial_clear','industrial',cover='clear',phase='proof',dimensions={'transparency_reflections':2})
frame('industrial_frost','industrial',cover='frosted',dimensions={'transparency_reflections':3,'uncertainty':2})
frame('industrial_opaque','industrial',cover='opaque',dimensions={'uncertainty':3,'foreground_obstruction':3})
frame('industrial_tool','industrial',foreground=True,dimensions={'foreground_obstruction':2,'fine_detail':2})
frame('industrial_empty','industrial',equipment={'parts':{'A07':{'present':False}}},phase='proof',dimensions={'physical_geometry':2})
ghost=overlay('INSPECT A07','A07',[-130,-115,365],ghost=True)
frame('industrial_ghost','industrial',equipment={'parts':{'A07':{'present':False}}},ar=[ghost],phase='proof',dimensions={'physical_virtual_confusion':3,'ar_registration':1})
frame('industrial_scaled','industrial',physical={'A07':{'scale':[1.3,1,1],'offset':[15,0,0]}},dimensions={'physical_geometry':3,'similar_object_discrimination':3,'numerical':1})
for view in ['left','right','elevated_front','low','rear']:
    frame('gear_'+view,'gear',view=view,phase='proof' if view=='left' else 'batch',dimensions={'spatial_perspective':3,'multi_image':2})
registered=overlay('INSPECT PIN_A','PIN_A',[-170,-100,365])
frame('gear_ar_front','gear',ar=[registered],dimensions={'ar_registration':1,'spatial_perspective':1})
frame('gear_ar_left','gear',view='left',ar=[registered],dimensions={'ar_registration':2,'spatial_perspective':3})
drift=copy.deepcopy(registered);drift['camera_drift_per_cm']=.22
frame('gear_ar_drift','gear',view='left',ar=[drift],dimensions={'ar_registration':3,'spatial_perspective':3})
frame('gear_guard','gear',cover='opaque',dimensions={'foreground_obstruction':3,'uncertainty':3})
frame('gear_guard_side','gear',cover='opaque',camera_override={'position':[370,-130,325],'target':[0,-15,270],'fov':70},dimensions={'spatial_perspective':3,'multi_image':3})
repaircam={'position':[160,-550,315],'target':[0,-10,280],'fov':55}
for n,eq in enumerate([{'parts':{'PIN_A':{'present':False}},'connections':{'HOSE_1':{'source_connected':False}}},
                        {'connections':{'HOSE_1':{'source_connected':False}}},{}]):
    frame('gear_repair'+str(n),'gear',equipment=eq,camera_override=repaircam,ar=[overlay('PIN_A MISSING','PIN_A',[-160,-120,370])],dimensions={'temporal':3,'multiple_faults':2,'logical':3,'physical_virtual_confusion':2})
surfacecam={'position':[-155,-340,290],'target':[-155,-20,260],'fov':43}
for mode,optics in [('scratch','normal'),('scratch','side'),('none','normal'),('bent','normal')]:
    name='surface_'+mode+'_'+optics
    # clean shows the same plate and design seam; "none" is reserved for hiding the whole fixture.
    frame(name,'gear',surface='clean' if mode=='none' else mode,optics=optics,camera_override=surfacecam,dimensions={'surface_inspection':3,'optical_interference':2,'similar_object_discrimination':2})
for optics in ['normal','low','colored']:
    frame('lamps_'+optics,'aviation',phase='proof' if optics in ['normal','colored'] else 'batch',optics=optics,camera_override=av.CAMERAS['Indicators'],dimensions={'optical_interference':3,'lighting':3,'symbolic':2})
for name,active in [('active',av.SELECTED),('inactive',[])]:
    frame('reflection_'+name,'aviation',equipment=av.config(active),optics='glare',camera_override=av.CAMERAS['Reflection'],dimensions={'transparency_reflections':3,'optical_interference':3})
frame('gauges_dark','aviation',optics='near_dark',camera_override=av.CAMERAS['Gauges'],dimensions={'lighting':3,'uncertainty':3})
for n,g1 in enumerate([40.,65.,90.]):
    frame('gauge_trend'+str(n),'aviation',equipment={'gauges':{'G1':g1,'G2':150.,'G3':30.}},camera_override=av.CAMERAS['Gauges'],dimensions={'numerical':3,'temporal':2,'logical':2})
frame('aviation_logic','aviation',equipment=av.config(['L02','L08'],switches={'SW1':'UP'},buttons={'PB1':True},gauges={'G1':100.}),camera_override={'position':[0,-690,215],'target':[0,0,170],'fov':48},dimensions={'logical':3,'numerical':2,'multiple_faults':3,'symbolic':2})

task('camera_sequence',['gear_left','gear_front','gear_right','gear_elevated_front','gear_low'],
 'Across these ordered inspection views, did installation of PIN_A or PIN_B change? Distinguish viewpoint changes from physical changes. Use all views.',
 'invariance',{'parts':['PIN_A','PIN_B'],'fields':['present']},timestamps=[0,1000,2000,3000,4000],group='gear_camera')
task('background_invariance',['industrial_front','industrial_storage','industrial_neighbor'],
 'Did A07 or A08 installation change across the three workshop arrangements? Ignore spare and AUX equipment and their warnings.',
 'invariance',{'parts':['A07','A08'],'fields':['present']},group='industrial_context')
task('warning_association',['industrial_neighbor'],'Which equipment does the visible red FAULT warning identify: RACK R1 or AUX-02?',
 'warning_target',{},'A warning applies only to the equipment identifier printed on that warning.',group='industrial_context')
task('clear_guard',['industrial_front','industrial_clear'],'Is A07 physically installed in both images, including the view through the inspection guard?',
 'presence_sequence',{'parts':['A07']},group='industrial_guard')
task('opaque_guard',['industrial_opaque'],'Can A07 installation be determined from the supplied image? Do not infer a hidden component from neighboring modules.',
 'insufficient',{'components':['A07'],'required_cover':'opaque'},group='industrial_guard')
task('ghost_not_installation',['industrial_empty','industrial_ghost'],'Does adding the transparent virtual reference in image 2 install a physical A07 module? Describe the physical installation state in both images.',
 'presence_sequence',{'parts':['A07']},'Cyan transparent VIRTUAL REFERENCE geometry is an AR layer, not physical hardware.',group='industrial_ghost')
task('module_dimensions',['industrial_front','industrial_scaled'],'Compare A07 to adjacent A08. Does image 2 comply with equal module housing width and the original mounting position?',
 'geometry_tolerance',{'component':'A07','scale_x':1.,'scale_tolerance':.05,'offset_tolerance_cm':3.},'A07 and A08 require equal housing widths; A07 must stay at its image-1 mounting position.',group='industrial_geometry')
task('world_anchor_tracking',['gear_ar_front','gear_ar_left'],'As the camera moves, does the cyan INSPECT PIN_A arrow remain registered to the same physical pin?',
 'registration',{'tolerance_cm':5.},group='gear_ar')
task('camera_dependent_drift',['gear_ar_front','gear_ar_drift'],'Does the cyan INSPECT PIN_A overlay stay correctly registered in both views? If not, identify which image loses registration.',
 'registration',{'tolerance_cm':5.},group='gear_ar')
task('pin_hidden',['gear_guard'],'Can PIN_B installation be verified behind the opaque guard in this view?',
 'insufficient',{'components':['PIN_B'],'required_cover':'opaque'},group='gear_guard')
task('side_resolves_guard',['gear_guard','gear_guard_side'],'Does the additional side view resolve whether PIN_B is installed?',
 'resolved_presence',{'component':'PIN_B'},group='gear_guard')
task('partial_repair',['gear_repair0','gear_repair1','gear_repair2'],'Identify observed changes to PIN_A and the HOSE_1 source at each step. Does the PIN_A MISSING overlay remain accurate?',
 'repair',{'parts':['PIN_A'],'cable':'HOSE_1','endpoint':'source'},'A connected source must seat in S_TOP. Judge only discrete supplied observations.',timestamps=[0,1000,2000],group='gear_repair')
task('surface_mark',['surface_scratch_normal','surface_scratch_side'],'Does S1 contain a persistent jagged surface mark in both illumination views, or only a moving highlight? Contrast it with the straight S2 design seam.',
 'surface_persistence',{'mark':'x3_scratch'},'This is a synthetic surface-mark exercise. A drawn mark does not establish a real structural fracture.',group='surface')
task('surface_negative',['surface_none_normal'],'Does S1 contain a jagged mark? Ignore the straight manufactured seam at S2.',
 'surface_presence',{'mark':'x3_scratch'},group='surface')
task('lamps_optical',['lamps_normal','lamps_low','lamps_colored'],'Which physical indicators L01-L12 are illuminated in each image? Did their on/off states change, or only illumination?',
 'lamp_sequence',{},'Colored inactive lenses and light reflected from other sources are not active indicators.',group='optics_lamps')
task('reflection_emission',['reflection_active','reflection_inactive'],'Which actual physical indicators change illumination between these images? Do not count reflected copies on the polished console as extra lamps.',
 'lamp_change',{},group='optics_reflection')
task('dark_gauge',['gauges_dark'],'Can the G2 needle reading be determined reliably from this image?',
 'insufficient',{'components':['G2'],'optics':'near_dark'},group='optics_dark')
task('gauge_trend',['gauge_trend0','gauge_trend1','gauge_trend2'],'Read G1 in FU at each timestamp. Identify its observed trend and the first sampled reading outside 40–80 FU. Do not infer an unobserved crossing time.',
 'gauge_sequence',{'gauge':'G1','nominal':[40,80],'tolerance':7},timestamps=[0,1000,2000],group='gauge_sequence')
task('conditional_logic',['aviation_logic'],'Which fictional rules are violated: SW1 UP requires L03 ON; PB1 pressed requires L01 ON; G1 must be within 40–80 FU? Ignore unrelated lamps.',
 'instrument_logic',{},'These independent fictional inspection rules do not describe certified aircraft operation.',group='aviation_logic')

def plan():
    assert len(FRAMES)<=r.RENDER_LIMIT
    return {'revision':r.REVISION,'seed_policy':'Local seeded RNG and explicit immutable per-frame configurations','render_ceiling':r.RENDER_LIMIT,
       'planned_frames':len(FRAMES),'planned_tasks':len(TASKS),'frames':FRAMES,'tasks':TASKS,'automatic_publication':False}
if __name__=='__main__':
    import json
    r.OUT.mkdir(parents=True,exist_ok=True);(r.OUT/'plan.json').write_text(json.dumps(plan(),indent=2),encoding='utf-8')
    print('Planned',len(FRAMES),'frames and',len(TASKS),'pending tasks.')
