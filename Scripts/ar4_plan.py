"""Immutable evidence definitions. Proof gate precedes the remaining bounded batch."""
import copy
import ar4_spec as s
from stage7_factory import digest
import stage5_spec as av
FRAMES={};TASKS=[]
def frame(name,kind,phase='batch',pcb=False,pcb_bridge=False,**kw):
    c=s.sample(kind,**kw);c['pcb_active']=pcb;c['pcb_bridge']=pcb_bridge
    if pcb:c['pcb_geometry_revision']=2
    FRAMES[name]={'name':name,'key':'x_'+digest({'name':name,'configuration':c})[:20],'configuration':c,'phase':phase};return name
def task(name,images,question,rule,scope=None,rules='',category='AR_geometry',group=None,times=None):
    t={'task_id':'x_'+digest('AR4:'+name)[:20],'family':name,'frames':images,'question':question,'rule':rule,'scope':scope or {},
       'fictional_rules':rules,'reasoning_category':category,'group':group or name,'validation_status':'pending'}
    if times:t['timestamps_ms']=times
    TASKS.append(t)
I={'position':[80,-500,305],'target':[0,-15,250],'fov':56}
IL={'position':[-260,-380,300],'target':[40,-15,250],'fov':54}
ghost=s.ghost()
frame('i_none','industrial',phase='proof',camera=I)
frame('i_registered','industrial',phase='proof',camera=I,virtual=[ghost])
frame('i_wrong','industrial',phase='proof',camera=I,virtual=[s.ghost(rotation=[180,0,0],scale=[1.35,1.35,1.35],translation_cm=[55,-5,0])])
frame('i_world_left','industrial',camera=IL,virtual=[ghost])
frame('i_drift_left','industrial',camera=IL,virtual=[s.ghost(camera_drift_per_cm=.22)])
frame('i_empty','industrial',camera=I,equipment={'parts':{'A07':{'present':False}}})
frame('i_empty_virtual','industrial',camera=I,equipment={'parts':{'A07':{'present':False}}},virtual=[ghost])
frame('i_stale','industrial',camera=I,physical={'A07':{'offset':[25,0,0]}},virtual=[s.ghost(tracking='world_stale')])
frame('i_exploded','industrial',camera=IL,virtual=[s.ghost(exploded=True)])
frame('i_depth','industrial',camera=IL,virtual=[s.ghost(translation_cm=[0,45,0],depth_test=False)])
frame('i_competing','industrial',camera=I,virtual=[s.ghost(instruction='REFERENCE A07'),s.ghost('A08',rotation=[180,0,0],color='amber',instruction='REFERENCE A08')])
frame('i_partial_plug','industrial',camera={'position':[160,-325,280],'target':[60,-35,230],'fov':47},physical={'H07_source':{'offset':[0,-18,0]}},virtual=[s.ghost('H07_source',tracking='world_stale')])
frame('i_background','industrial',view='wide')
G={'front':{'position':[190,-760,320],'target':[0,0,200],'fov':58},
   'left':{'position':[-420,-70,255],'target':[0,0,210],'fov':65},
   'right':{'position':[420,-70,255],'target':[0,0,210],'fov':65},
   'top_down':{'position':[0,-5,660],'target':[0,0,170],'fov':60},
   'bottom_up':{'position':[75,-250,18],'target':[0,0,250],'fov':85},
   'elevated_side':{'position':[320,-360,560],'target':[0,0,200],'fov':64},
   'low':{'position':[40,-620,20],'target':[0,0,200],'fov':62}}
for name,cam in G.items():frame('g_'+name,'gear',phase='proof' if name in ['front','top_down','bottom_up'] else 'batch',camera=cam)
frame('g_assembly','gear',camera=G['elevated_side'],virtual=[s.ghost('TOP_BRACKET'),s.ghost('PIN_A'),s.ghost('PIN_B')])
for name,optics,cam,dof in [('normal','normal',av.CAMERAS['Overview'],{}),('glare','glare',av.CAMERAS['Reflection'],{}),
                          ('flashlight','flashlight',av.CAMERAS['Overview'],{}),('shadow','side',av.CAMERAS['Overview'],{}),
                          ('defocus','normal',av.CAMERAS['Gauges'],{'focus_cm':160,'fstop':.8})]:
    frame('v_'+name,'aviation',phase='proof' if name in ['normal','glare'] else 'batch',camera=cam,optics=optics,dof=dof)
frame('i_guard','industrial',camera=I,cover='clear')
frame('i_obstruction','industrial',camera=I,cover='opaque')
P={'position':[300,-80,530],'target':[300,0,110],'fov':44}
PA={'position':[515,-230,340],'target':[300,0,112],'fov':45}
frame('pcb_baseline','industrial',phase='proof',pcb=True,camera=P)
frame('pcb_faults','industrial',phase='proof',pcb=True,pcb_bridge=True,camera=P,physical={'PCB_U1':{'rotation':[0,180,0]},'PCB_C2':{'present':False},'PCB_U1_pin3':{'present':False}})
frame('pcb_empty','industrial',pcb=True,camera=PA,physical={'PCB_U1':{'present':False}})
frame('pcb_ghost','industrial',pcb=True,camera=PA,physical={'PCB_U1':{'present':False}},virtual=[s.ghost('PCB_U1',translation_cm=[0,0,3])])
frame('pcb_baseline_angle','industrial',pcb=True,camera=PA)
frame('layer_background_off','industrial',camera=I,background=False)
frame('layer_foreground_on','industrial',camera=I,foreground=True)
frame('seed_probe_a','industrial',view='wide',seed=84101,seed_variation=True,virtual=[s.ghost()])
frame('seed_probe_b','industrial',view='wide',seed=84102,seed_variation=True,virtual=[s.ghost()])

REG='A correctly registered virtual component matches the corresponding physical anchor within 5 cm, orientation within 5 degrees and size within 5%. Its reference offset is 5 cm toward the observer-facing panel surface. Cyan/amber translucent geometry is virtual, never evidence of physical installation.'
task('matched_AR_geometry',['i_none','i_registered','i_wrong'],'The same physical equipment is shown without AR, with one virtual reference, and with another virtual reference. Which AR view fits A07, and which has position, orientation or size errors?', 'virtual_fit',rules=REG,group='industrial_AR')
task('world_anchored_multiview',['i_registered','i_world_left'],'Does the 3D virtual A07 remain registered as the camera moves to the left?', 'virtual_fit',rules=REG,group='industrial_AR')
task('tracking_drift',['i_registered','i_drift_left'],'Does the virtual A07 drift relative to physical A07 during the viewpoint change? Identify the incorrect view.', 'virtual_fit',rules=REG,group='industrial_AR')
task('ghost_missing_hardware',['i_empty','i_empty_virtual'],'Is A07 physically installed in either image, or is the visible addition only virtual geometry?', 'physical_presence',{'components':['A07']},rules=REG,category='AR_physical_virtual_identity',group='industrial_empty')
task('physical_move_stale_AR',['i_registered','i_stale'],'Between these images, did physical A07 move, did its virtual reference follow, and is the second reference still registered?', 'stale_tracking',{'component':'A07'},rules=REG,category='AR_temporal_registration',group='industrial_AR',times=[0,1000])
task('exploded_reference',['i_world_left','i_exploded'],'Did the physical module come apart, or did only the virtual reference separate into an exploded view?', 'exploded',category='AR_exploded_geometry',group='industrial_AR')
task('incorrect_virtual_depth',['i_world_left','i_depth'],'Is the virtual reference consistently placed at the physical front surface in both views? Inspect its depth and occlusion relative to the cabinet.', 'virtual_depth',rules=REG,category='AR_depth_occlusion',group='industrial_AR')
task('competing_components',['i_competing'],'Which virtual reference matches its corresponding physical component orientation: A07, A08, both, or neither?', 'virtual_orientation',rules=REG,category='AR_competing_references',group='industrial_competing')
task('partial_connector_vs_ghost',['i_partial_plug'],'Is the physical H07 source fully seated, despite the virtual reference at its socket?', 'connector',{'cable':'H07','endpoint':'source'},'The actual physical plug must seat within 3 cm of A07_J1. A cyan virtual plug does not count.',category='AR_misleading_physical_fault',group='industrial_connector')
task('left_centre_right',['g_left','g_front','g_right'],'Across the ordered left, centre and right views, did either wheel or the top mounting bracket physically change?', 'invariance',{'parts':['WHEEL_L','WHEEL_R','TOP_BRACKET'],'fields':['present','position_cm','rotation_degrees']},category='non_AR_spatial_control',group='gear_camera',times=[0,1000,2000])
task('bottom_middle_top',['g_bottom_up','g_front','g_elevated_side'],'Did the physical landing-gear fixture change, or did only the observation angle change from bottom to middle to elevated?', 'invariance',{'parts':['WHEEL_L','WHEEL_R','TOP_BRACKET'],'fields':['present','position_cm','rotation_degrees']},category='non_AR_spatial_control',group='gear_camera',times=[0,1000,2000])
task('virtual_assembly',['g_elevated_side','g_assembly'],'Does the second view add physical bracket/pin hardware, or only a transparent multi-part virtual assembly?', 'physical_presence',{'components':['TOP_BRACKET','PIN_A','PIN_B']},category='AR_assembly_identity',group='gear_assembly')
task('optical_invariance',['v_normal','v_shadow','v_flashlight'],'Do physical lamp illumination states change across normal, directional-shadow and localized-light views? Use the actual lamps, not bright reflections.', 'lamp_sequence',category='non_AR_optical_control',group='aviation_optics')
task('reflection_identity',['v_normal','v_glare'],'Use the normal-light reference to identify illuminated physical indicators L01-L12 in the glare view. Do not count reflections on the polished console as extra lamps. Can bright lens color alone establish activation in image 2?', 'reflection_reference',category='non_AR_optical_control',group='aviation_reflection')
task('defocus_evidence',['v_defocus'],'Can the exact G2 reading be determined reliably from this defocused image?', 'defocus',category='non_AR_uncertainty_control',group='aviation_dof')
task('transparent_guard',['i_none','i_guard'],'Is A07 physically installed in both views, including behind the transparent inspection guard?', 'physical_presence',{'components':['A07']},category='non_AR_transparency_control',group='industrial_guard')
task('opaque_guard',['i_obstruction'],'Can physical A07 installation be verified behind the opaque inspection guard?', 'guard_hidden',{'component':'A07'},category='non_AR_uncertainty_control',group='industrial_guard')
task('pcb_faults',['pcb_baseline','pcb_faults'],'Compared with the reference board, identify U1 orientation changes, any missing U1 pin, C2 presence and any solder-like bridge joining U1 pads 3 and 4.', 'pcb_faults',rules='The circular case mark must match the reference-board orientation. U1 requires eight physical pins. Pad numbers are fixed board references. No metal bridge may join neighboring pads. Fictional geometry only; no electrical functionality is claimed.',category='non_AR_fine_assembly_control',group='pcb')
task('pcb_ghost',['pcb_empty','pcb_ghost'],'Does the transparent U1 reference in the second image mean a physical IC has been installed?', 'pcb_presence',{'component':'PCB_U1'},category='AR_physical_virtual_identity',group='pcb_ghost')
task('pcb_multiview',['pcb_baseline','pcb_baseline_angle'],'Do both views show the same U1-U4 and C1-C4 component population despite the camera angle change?', 'pcb_population',category='non_AR_multiview_control',group='pcb')
def plan():
    assert len(FRAMES)<=s.RENDER_LIMIT
    return {'revision':s.REVISION,'render_ceiling':s.RENDER_LIMIT,'planned_frames':len(FRAMES),'planned_tasks':len(TASKS),'frames':FRAMES,'tasks':TASKS,'automatic_publication':False}
