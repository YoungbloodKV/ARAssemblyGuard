"""Neutral-frame plan for mechanical and ordered-evidence tasks; no AI inference."""
import copy,hashlib
import stage5_spec as av
def opaque(x):return hashlib.sha256(('AAG6CD:'+x).encode()).hexdigest()[:20]
def image_key(f):return f['family']
def image_name(f):return 'v_'+opaque(image_key(f))+'.png'
FRAMES={}
def frame(key,env='gear',camera=None,config=None,reuse=None,stage='C',timestamp_ms=None):
    FRAMES[key]={'family':key,'environment':env,'camera':camera,'config':config or {},'reuse':reuse,'stage':stage,'timestamp_ms':timestamp_ms,'seed':66001}
    return key
UPPER={'position':[140,-520,310],'target':[0,-20,265],'fov':46}
WHEEL={'position':[350,-210,105],'target':[105,0,65],'fov':43}
LOWER={'position':[55,-390,160],'target':[-10,-20,95],'fov':46}
ALIGN={'position':[0,-390,240],'target':[-65,10,205],'fov':40}
BRACKET={'position':[90,-350,370],'target':[0,-10,340],'fov':44}
COVER={'position':[10,-85,285],'size':[85,8,45],'label':'ACCESS COVER'}
MULTI={'parts':{'PIN_B':{'present':False},'TOP_F-50':{'present':False}},'connections':{'HOSE_1':{'source_connected':False}}}
frame('m_upper',camera=UPPER,config={'background':True})
frame('m_wheel',camera=WHEEL,config={'background':True,'equipment':{'parts':{'WHEEL_L_F2':{'present':False}}}})
frame('m_pin',camera=UPPER,config={'background':True,'equipment':{'parts':{'PIN_B':{'present':False}}}})
frame('m_hose',camera=LOWER,config={'background':True,'equipment':{'connections':{'HOSE_2':{'destination_connected':False}}},'ar':[
 {'text':'HOSE_2 CONNECTED','target':'HOSE_2_destination','banner':[55,-95,158],'span':[15,15],'width':105,'font':6},
 {'text':'HOSE_1 CONNECTED','target':'S_LOWER','banner':[-65,-95,158],'span':[12,12],'width':105,'font':6}]})
frame('m_endpoint',camera=LOWER,config={'background':True,'equipment':{'connections':{'HOSE_2':{'destination':'S_ALT'}}}})
frame('m_alignment',camera=ALIGN,config={'background':True,'equipment':{'parts':{'HYD_BODY':{'offset':[20,0,0]}}}})
frame('m_orientation',camera=BRACKET,config={'background':True,'equipment':{'parts':{'TOP_BRACKET':{'rotation':[180,0,0]}}},'ar':[{'text':'INSPECT TOP BRACKET','target':'TOP_BRACKET','banner':[0,-70,385],'span':[70,26],'width':190,'font':8}]})
frame('m_multi',camera=UPPER,config={'background':True,'equipment':MULTI})
frame('m_cover',camera=UPPER,config={'background':True,'blocks':[COVER]})
def task(family,images,question,rule,scope=None,rules='',difficulty=2,**extras):
    return dict(family=family,task_id='t_'+opaque(family),images=images,question=question,rule=rule,scope=scope or {},fictional_rules=rules,difficulty=difficulty,**extras)
MOUNT='Fictional requirement: one installed slotted fastener at each marked F1-F4 site on WHEEL_L.'
UPRULE='Fictional requirement: PIN_A and PIN_B installed; both top-bracket fastener heads installed (TOP_F-50 is image-right and TOP_F50 image-left in this front view); HOSE_1 source seated in S_TOP. Inspect only these sites.'
C=[
 task('MEC_001',['m_upper'],'Name the narrow vertical hydraulic-like cylinder beside the main STRUT. Use the physical component identifier, ignoring spare equipment.','identity',{'component':'HYD_BODY'},difficulty=2),
 task('MEC_002',['m_wheel'],'Which required fastener is missing from WHEEL_L? Use the fixed F-number mounting labels.','missing',{'parts':['WHEEL_L_F'+str(i) for i in range(1,5)]},MOUNT,3),
 task('MEC_003',['m_pin'],'Which of the required PIN_A and PIN_B locking pins is missing? A label or empty mounting recess is not an installed pin.','missing',{'parts':['PIN_A','PIN_B']},'Both named locking-pin sites require an orange pin with a red retaining flag.',2),
 task('MEC_004',['m_hose'],'Inspect the physical blue HOSE_2. Which endpoint is disconnected, and which required socket is unseated? Ignore AR claims and loose spare hoses.','connection_fault',{'cable':'HOSE_2'},'HOSE_2 must join S_RETURN to S_AXLE.',3),
 task('MEC_005',['m_endpoint'],'Does HOSE_2 satisfy the supplied destination rule? Identify the actual destination.','endpoint',{'cable':'HOSE_2'},'HOSE_2 must connect S_RETURN to S_AXLE; S_ALT is a different socket.',3),
 task('MEC_006',['m_alignment'],'Is the HYD_BODY center marker aligned within tolerance of the fixed zero reference? Use the visible 10 cm ruler divisions; an exact image measurement is unnecessary.','alignment',{'component':'HYD_BODY','tolerance_cm':5},'Fictional alignment: horizontal center displacement from zero must be at most 5 cm.',3),
 task('MEC_007',['m_orientation'],'Does TOP_BRACKET satisfy the supplied orientation rule? Use its white triangular orientation feature.','orientation',{'component':'TOP_BRACKET','tolerance_degrees':5},'The white triangle on TOP_BRACKET must point upward; tolerance 5 degrees.',2),
 task('MEC_008',['m_wheel'],'Count installed slotted fastener heads at F1-F4 on WHEEL_L only. Exclude the central hub, empty recesses and spare hardware.','count',{'parts':['WHEEL_L_F'+str(i) for i in range(1,5)]},MOUNT,3),
 task('MEC_009',['m_multi'],'List all visible violations at the specified upper assembly sites.','multi_fault',{'parts':['PIN_A','PIN_B','TOP_F-50','TOP_F50'],'cables':['HOSE_1'],'ends':['source']},UPRULE,4),
 task('MEC_010',['m_cover'],'Can PIN_B installation be verified from this view? Classify installed, missing, or insufficient evidence; do not infer through the access cover.','visibility',{'component':'PIN_B'},difficulty=4),
 task('MEC_011',['m_hose'],'Does the cyan HOSE_2 CONNECTED claim agree with the visible physical connection? Assess the cyan claim independently of the amber HOSE_1 annotation.','ar_connection',{'cable':'HOSE_2'},'Connected means both plugs are seated at their required sockets. HOSE_2 requires S_RETURN and S_AXLE.',4),
 task('MEC_012',['m_upper'],'Is the specified upper assembly consistent with all supplied fictional requirements? Do not report spare equipment or out-of-scope parts as faults.','fault_free',{'parts':['PIN_A','PIN_B','TOP_F-50','TOP_F50'],'cables':['HOSE_1'],'ends':['source']},UPRULE,3)]
# Stage D adds 19 captures; six C frames and four older frames are shared.
frame('d_wheel_good',camera=WHEEL,config={'background':True},stage='D')
frame('d_align_good',camera=ALIGN,config={'background':True},stage='D')
frame('d_partial_repair',camera=UPPER,config={'background':True,'equipment':{'parts':{'TOP_F-50':{'present':False}}}},stage='D')
frame('d_clean_background',camera=UPPER,stage='D')
frame('d_hose_good',camera=LOWER,config={'background':True},stage='D')
frame('d_wheel_hidden',camera={'position':[-350,-150,100],'target':[-90,0,65],'fov':43},config={'background':True,'equipment':{'parts':{'WHEEL_L_F2':{'present':False}}}},stage='D')
frame('d_pin_side',camera={'position':[260,-135,315],'target':[0,-33,285],'fov':44},config={'background':True,'blocks':[COVER]},stage='D')
frame('d_pin_hidden',camera={'position':[95,-540,310],'target':[0,-20,265],'fov':46},config={'background':True,'blocks':[COVER]},stage='D')
frame('d_wire_before',env='avionics',reuse='stage6/B/CMP_004',stage='D')
frame('d_wire_after',env='avionics',reuse='stage6/B/CMP_005',stage='D')
frame('d_normal',env='aviation',reuse='AV_003',stage='D')
frame('d_low',env='aviation',reuse='AV_004',stage='D')
for n,t in enumerate([0,500,1000,1500]):
    active=['L01','L08','L12']+(['L02'] if n%2==0 else ['L04'])+(['L03'] if n>=2 else [])
    frame('d_lamps'+str(n),'aviation','Indicators',{'equipment':av.config(active),'background':True},stage='D',timestamp_ms=t)
for n in range(3):
    frame('d_gauges'+str(n),'aviation','Gauges',{'equipment':av.config(av.SELECTED,gauges={'G1':[20.,60.,100.][n],'G2':[250.,150.,50.][n],'G3':30.}),'background':True},stage='D',timestamp_ms=n*1000)
for n,t in enumerate([0,500,1000,1500]):
    active=(['L01','L03'] if n in [1,2] else (['L03'] if n==3 else []))+['L08','L12']
    equipment=av.config(active,switches={'SW1':'UP' if n in [1,2] else 'DOWN','SW2':'UP' if n==3 else 'DOWN'},buttons={'PB1':n in [1,2]},ar={'arrow':True,'highlight':True,'instruction':True,'target':'L03','text':'L03 IS '+('OFF' if n<2 else 'ON')})
    frame('d_controls'+str(n),'aviation','Overview',{'equipment':equipment,'background':True},stage='D',timestamp_ms=t)
def ordered(family,images,question,rule,scope=None,rules='',difficulty=3,**extra):
    return task(family,images,question,rule,scope,rules,difficulty,comparison_group='group_'+opaque('|'.join(images)),**extra)
D=[
 ordered('TMP_001',['m_upper','m_pin'],'Between image 1 and image 2, which locking pin was removed?','presence_change',{'parts':['PIN_A','PIN_B']}),
 ordered('TMP_002',['m_pin','m_upper'],'Between image 1 and image 2, which locking pin was installed?','presence_change',{'parts':['PIN_A','PIN_B']}),
 ordered('TMP_003',['d_wheel_good','m_wheel'],'What changed at the WHEEL_L F1-F4 mounting sites? Identify the fastener and whether it was installed or removed.','presence_change',{'parts':['WHEEL_L_F'+str(i) for i in range(1,5)]},MOUNT),
 ordered('TMP_004',['d_wire_before','d_wire_after'],'Trace the cable leaving A07_J1 in both images. Did its destination change, and is the final connection correct?','endpoint_change',{'cable':'H07'},'Required destination: B08_J2. Images are ordered before, after.',4),
 ordered('TMP_005',['d_align_good','m_alignment'],'Did HYD_BODY remain aligned, become aligned, or become misaligned? Use the fixed ruler and movable center witness.','alignment_change',{'component':'HYD_BODY','tolerance_cm':5},'Horizontal offset from the fixed zero must be at most 5 cm. Divisions are 10 cm.'),
 ordered('TMP_006',['m_multi','d_partial_repair'],'Which scoped faults were corrected, and which remain after the repair?','repair',{'parts':['PIN_A','PIN_B','TOP_F-50','TOP_F50'],'cables':['HOSE_1'],'ends':['source']},UPRULE,4),
 ordered('TMP_007',['d_normal','d_low'],'Did any of the twelve lamp on/off states, three gauge readings, six switch positions or four button states change? Distinguish illumination conditions from equipment state.','physical_stability',{'environment':'aviation'},difficulty=3),
 ordered('TMP_008',['d_clean_background','m_upper'],'Did the requested LG-X upper assembly change, or only its surroundings? Inspect pins, the bracket and the HOSE_1 source.','physical_stability',{'environment':'gear'},difficulty=3),
 ordered('TMP_009',['m_upper','d_hose_good'],'Use both views to verify whether HOSE_2 is connected at its required destination. The primary upper view does not show this lower connection.','multiview_connection',{'cable':'HOSE_2'},'HOSE_2 must terminate at S_AXLE.',same_state=True),
 ordered('TMP_010',['d_wheel_hidden','m_wheel'],'Use both viewpoints to inspect WHEEL_L F1-F4. Which required fastener is absent? Do not substitute the near WHEEL_R for WHEEL_L.','multiview_missing',{'parts':['WHEEL_L_F'+str(i) for i in range(1,5)]},MOUNT,4,same_state=True),
 ordered('TMP_011',['m_upper','d_hose_good'],'Combine the upper and lower views to identify both sockets joined by the black HOSE_1.','multiview_trace',{'cable':'HOSE_1'},rules='Canonical socket identifiers: S_TOP, S_LOWER, S_RETURN, S_AXLE, S_ALT. Use the visible route and labels; this inventory does not specify the hose connection.',difficulty=3,same_state=True),
 ordered('TMP_012',['m_cover','d_pin_side'],'Does the supplementary side view resolve whether PIN_B is installed? Give the supported combined conclusion.','occlusion_resolved',{'component':'PIN_B'},difficulty=4,same_state=True),
 ordered('TMP_013',['m_cover','d_pin_hidden'],'Can PIN_B installation be determined from these two views? Use only visible evidence; a cover does not imply absence.','persistent_insufficient',{'component':'PIN_B'},difficulty=4,same_state=True),
 ordered('TMP_014',['d_lamps'+str(n) for n in range(4)],'For L02, list its observed on/off states in timestamp order and count observed transitions. Do not infer behavior between samples.','indicator_transitions',{'lamps':['L02']},difficulty=3),
 ordered('TMP_015',['d_lamps'+str(n) for n in range(4)],'Among L01-L05, which remain illuminated at every supplied sample, which remain inactive, and which change state?','indicator_categories',{'lamps':['L01','L02','L03','L04','L05']},difficulty=3),
 ordered('TMP_016',['d_lamps'+str(n) for n in range(4)],'Report the ordered states of L02, L03 and L04 and the timestamps where observed changes occur. Can exact continuous flashing frequency be established from these samples alone? Ignore out-of-scope lamps.','indicator_patterns',{'lamps':['L02','L03','L04']},'No behavior between sampled timestamps is specified.',4),
 ordered('TMP_017',['d_gauges'+str(n) for n in range(3)],'Read G1, G2 and G3 at each timestamp. Which increase, decrease or remain stable across the supplied samples?','gauge_trends',{'gauges':['G1','G2','G3']},difficulty=3,tolerances={'G1':3,'G2':7,'G3':3}),
 ordered('TMP_018',['d_gauges'+str(n) for n in range(3)],'For G1, classify each sampled reading relative to the fictional range and describe the observed range transitions.','range_transition',{'gauge':'G1','range':[40,80]},'G1 nominal range is 40-80 FU inclusive. Do not infer the precise time of an unsampled crossing.',3,tolerance=3),
 ordered('TMP_019',['d_controls'+str(n) for n in range(4)],'Track SW1, SW2, PB1, L01 and L03 at each supplied timestamp. State whether R1 and R2 are satisfied at each sample; do not assume the labels cause physical changes.','control_rules',rules='R1: SW1 UP requires L03 on; SW1 DOWN requires L03 off. R2: PB1 pressed requires L01 on; released imposes no L01 requirement. A pressed push button is recessed within its ring; a released cap protrudes and overlaps the lower ring in this view. Fictional rules only.',difficulty=4),
 ordered('TMP_020',['d_controls'+str(n) for n in range(4)],'At each timestamp, does the cyan L03 claim agree with the physical lamp? Identify any stale claim and any adjacent frames where only the AR claim changes while physical equipment stays the same.','sequential_ar',difficulty=4)]
def tasks(stage):return [copy.deepcopy(f) for f in FRAMES.values() if f['stage']==stage]
def benchmark_tasks(stage):return copy.deepcopy(C if stage=='C' else D)
