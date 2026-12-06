"""Seeded Visual Task Factory planning. Pure Python; no evaluator or downloads."""
import copy, hashlib, math, random
import stage5_spec as av

REVISION='Revision_01'
OUTPUT_REVISION='Revision_02'
VERSION='7.1'
LAYERS={'1':'primary_physical_equipment','2':'surroundings_and_wiring','3':'foreground_and_occlusion','4':'virtual_AR_and_ghosts'}
CAMERAS={
 'industrial':{'position':[0,-1010,285],'target':[0,20,190],'fov':58},
 'avionics':{'position':[0,-1140,310],'target':[0,30,205],'fov':58},
 'aviation':{'position':[80,-650,350],'target':[0,-35,175],'fov':78},
 'gear':{'position':[220,-970,320],'target':[0,15,195],'fov':58}}

def digest(x):
    import json
    return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def opaque(x):return hashlib.sha256(('AAG7R1:'+x).encode()).hexdigest()[:20]
def image_name(frame):return 'v_'+opaque(frame['family'])+'.png'
def merge(a,b):
    a=copy.deepcopy(a)
    for k,v in b.items():a[k]=merge(a[k],v) if isinstance(v,dict) and isinstance(a.get(k),dict) else copy.deepcopy(v)
    return a

def sample(kind,difficulty,seed,*,equipment=None,layers=None,camera=None,ar=None,blocks=None,fault_profile=None,sample_objects=True,routing_style=None):
    if kind not in CAMERAS or difficulty not in [1,2,3,4]:raise ValueError('Unknown factory environment/difficulty')
    if fault_profile in ['wheel_fastener','gear_multiple'] and kind!='gear':raise ValueError('Mechanical faults require gear environment')
    if fault_profile=='avionics_multiple' and kind!='avionics':raise ValueError('Avionics fault requires avionics environment')
    if fault_profile=='missing_module' and kind not in ['industrial','avionics']:raise ValueError('Module fault requires a cabinet environment')
    rng=random.Random(seed);cx={'industrial':235,'avionics':335,'aviation':340,'gear':245}[kind]
    width={'industrial':200,'avionics':460,'aviation':420,'gear':290}[kind]
    racks=[{'position':[sign*(cx+outer*150)+rng.uniform(-18,18),80+outer*90+rng.uniform(-20,20),0],
            'variant':rng.choice(['Panel','MachineBlue','MachineTan']),'yaw':rng.uniform(-6,6)} for sign in [-1,1] for outer in [0,1]]
    cables=[]
    count={1:0,2:40,3:54,4:64}[difficulty]
    for n in range(64):
        side=1 if n%2 else -1;col=rng.choice(['WireBlack','WireBlack','WireBlue','WireOchre','WireIvory','WireGreen'])
        if n<20:
            x=side*(width/2+12+(n//2)*1.9);y=-35-(n%4)*3
            pts=[[x,y,365],[x+side*12,y-8,260],[x-side*8,y-5,140],[x+side*20,y,25]]
        elif n<40:
            z=90+(n-20)*12;endz=90+((n*7)%20)*12
            pts=[[-width/2-8,-48,z],[-width*.22,-63-rng.uniform(0,12),z-35],
                 [width*.22,-60-rng.uniform(0,12),endz-30],[width/2+8,-48,endz]]
        elif n<56:
            x=side*(cx+rng.uniform(-45,45));end=-side*(cx+rng.uniform(-45,45));z=rng.uniform(170,390)
            pts=[[x,60,z],[x*.45,105,z-65],[end*.45,110,z-100],[end,60,z-10]]
        else:
            x=side*(cx-25);z=360+rng.uniform(0,40)
            pts=[[x,80,z],[x+side*90,30,z-70],[x+side*55,-30,110],[x,-60,40]]
        for p in pts[1:3]:p[0]+=rng.uniform(-10,10);p[2]+=rng.uniform(-12,12)
        cables.append({'points':pts,'diameter':rng.uniform(.8,2.5),'material':col,'enabled':n<count,'semantic_role':'decorative_not_connection_graph'})
    eq=av.config(av.SELECTED) if kind=='aviation' else {}
    sampled_faults={}
    if fault_profile=='missing_module':sampled_faults={'parts':{rng.choice(['A07','A08']):{'present':False}}}
    elif fault_profile=='wheel_fastener':sampled_faults={'parts':{'WHEEL_L_F'+str(rng.choice([1,2,3,4])):{'present':False}}}
    elif fault_profile=='gear_multiple':
        sampled_faults={'parts':{rng.choice(['PIN_A','PIN_B']):{'present':False},rng.choice(['TOP_F-50','TOP_F50']):{'present':False}},'connections':{'HOSE_1':{'source_connected':False}}}
    elif fault_profile=='avionics_multiple':
        sampled_faults={'parts':{rng.choice(['A07_F1','A07_F2']):{'present':False},'A08':{'rotation':[180,0,0]}},'connections':{'H08':{'source_connected':False}}}
    elif fault_profile is not None:raise ValueError(fault_profile)
    eq=merge(eq,sampled_faults);eq=merge(eq,equipment or {})
    cam=copy.deepcopy(camera or CAMERAS[kind])
    sampled_camera_offset=[rng.uniform(-15,15),rng.uniform(-12,12),rng.uniform(-8,8)]
    if camera is None:cam['position']=[round(a+b,3) for a,b in zip(cam['position'],sampled_camera_offset)]
    annotations=copy.deepcopy(ar)
    if annotations is None:
        annotations=[]
        if difficulty>=3 and (layers or {}).get('4',True):
            targets={'industrial':['A07','A08','A09'],'avionics':['A07','B07','A08'],'aviation':['L03','L01','L06'],'gear':['PIN_A','PIN_B','TOP_BRACKET']}[kind]
            for n in range(rng.randint(2,3)):
                target=targets[n]
                annotations.append(overlay('INSPECT '+target,target,[-180+n*180,-110-n*15,370-n*20],ghost=difficulty==4 and n==0,ghost_offset=[rng.choice([-30,0,30]),-10,0]))
    for annotation in annotations:
        annotation['banner']=[annotation['banner'][0]+rng.uniform(-10,10),annotation['banner'][1]+rng.uniform(-8,8),annotation['banner'][2]+rng.uniform(-4,4)]
    result={'factory_version':VERSION,'environment':kind,'difficulty':difficulty,'seed':seed,
      'layers':{**{'1':True,'2':difficulty>=2,'3':difficulty>=3,'4':difficulty>=3},**(layers or {})},
      'racks':racks,'decorative_cables':cables,'foreground_shift':[rng.uniform(-18,18),rng.uniform(-15,15),0],
      'foreground_cable_count':{1:0,2:0,3:4,4:8}[difficulty],
      'lighting':{'background_lumens':rng.uniform(22000,34000),'temperature':rng.uniform(4400,6200),'inspection_yaw_offset':rng.uniform(-12,12)},
      'camera':cam,'sampled_camera_offset_cm':sampled_camera_offset,'equipment':eq,'sampled_faults':sampled_faults,
      'ar':annotations,'blocks':copy.deepcopy(blocks or []),'primary_cable_upgrade':difficulty>=2,'geometry_revision':1,
      'selection_policy':'Seed selects placement, materials, routes, cable density, lights, camera and optional fault choices; explicit overrides are recorded.'}
    if sample_objects:
        result['object_selection']={'racks':sorted([0,2,rng.choice([1,3])]+([1,3] if rng.random()>.55 else [])),
                                    'machines':sorted(rng.sample([0,1],rng.choice([1,2]))),
                                    'spare_wheels':[rng.random()>.3,rng.random()>.3]}
        result['object_selection']['racks']=sorted(set(result['object_selection']['racks']))
    if routing_style is not None:
        if routing_style!='bundled':raise ValueError('Unknown routing style')
        result['routing_style']=routing_style;result['geometry_revision']=2
        result['routing_slack_cm']=rng.uniform(8,22)
        for annotation in result['ar']:annotation['tip_offset_cm']=[12,-65,0]
    return result

FRAMES={}
def frame(key,kind,difficulty,seed,phase='batch',**kw):
    c=sample(kind,difficulty,seed,sample_objects=phase!='proof',**kw)
    FRAMES[key]={'family':key,'environment':kind,'phase':phase,'camera':c['camera'],'config':c,'seed':seed,'reuse':None,'revision':REVISION}
    return key

def overlay(text,target,banner,color='cyan',ghost=False,ghost_offset=None):
    return {'text':text,'target':target,'banner':banner,'color':color,'ghost':ghost,'ghost_offset':ghost_offset or [0,-4,0]}

for kind in CAMERAS:
    frame('before_'+kind,kind,1,71001,phase='proof',camera=CAMERAS[kind],layers={'2':False,'3':False,'4':False})
frame('proof_industrial','industrial',2,71101,phase='proof',camera=CAMERAS['industrial'])
frame('proof_avionics','avionics',3,71201,phase='proof',camera=CAMERAS['avionics'],ar=[
 overlay('INSPECT A07','A07',[210,-115,365]),overlay('CHECK B07','B07',[-210,-80,365],'amber')])
frame('proof_aviation','aviation',3,71301,phase='proof',camera=CAMERAS['aviation'],equipment={'lighting':'glare'},layers={'4':False})
frame('proof_gear','gear',3,71401,phase='proof',camera=CAMERAS['gear'],layers={'4':False})
frame('proof_ghost','avionics',4,71202,phase='proof',camera={'position':[80,-850,315],'target':[90,-15,235],'fov':62},equipment={'parts':{'A07':{'present':False}}},ar=[
 overlay('A07 INSTALLED','A07',[210,-125,365],ghost=True),overlay('INSPECT A07','A08',[-90,-165,345]),overlay('B07 REFERENCE','B07',[-220,-75,280],'amber',True,[0,-7,32])])
frame('proof_combined','gear',4,71402,phase='proof',camera={'position':[140,-690,315],'target':[0,-10,265],'fov':58},fault_profile='gear_multiple',ar=[
 overlay('PIN_B INSTALLED','PIN_B',[100,-130,370],ghost=True),overlay('HOSE_1 CONNECTED','S_TOP',[-150,-100,345],'amber'),overlay('BRACKET REFERENCE','TOP_BRACKET',[-190,-60,300],ghost=True,ghost_offset=[40,-10,0])])
for key,after in [('before_ghost','proof_ghost'),('before_combined','proof_combined')]:
    other=FRAMES[after]
    frame(key,other['environment'],1,other['seed'],phase='proof',camera=other['camera'],equipment=other['config']['equipment'],ar=[],layers={'2':False,'3':False,'4':False})

# The proof gate must pass before these frames can be rendered.
frame('i_ghost','industrial',3,72101,camera={'position':[80,-610,300],'target':[0,-10,245],'fov':58},equipment={'parts':{'A07':{'present':False}}},ar=[
 overlay('A07 INSTALLED','A07',[-100,-100,365],ghost=True),overlay('INSPECT A08','A08',[130,-130,350],'amber')])
frame('i_orientation','industrial',3,72102,camera={'position':[40,-520,350],'target':[0,-20,300],'fov':55},equipment={'parts':{'A09':{'rotation':[180,0,0]}}},ar=[])
frame('i_connection','industrial',3,72103,camera={'position':[40,-670,270],'target':[0,-20,200],'fov':52},equipment={'connections':{'H07':{'destination':'A02_J1'}}},ar=[])
frame('i_cover','industrial',4,72104,camera={'position':[20,-640,285],'target':[0,-20,240],'fov':55},blocks=[{'position':[45,-115,240],'size':[100,9,67]}],ar=[])
frame('i_control','industrial',2,72105,camera={'position':[35,-550,350],'target':[0,-20,300],'fov':54},ar=[])
frame('a_trace','avionics',3,72201,camera={'position':[0,-770,300],'target':[0,-20,235],'fov':50},ar=[])
frame('a_multiple','avionics',4,72202,camera={'position':[160,-490,300],'target':[130,-20,265],'fov':55},fault_profile='avionics_multiple',ar=[overlay('CHECK A07','A07',[200,-110,365])])
frame('a_cover','avionics',4,72203,camera={'position':[0,-850,270],'target':[0,-20,220],'fov':54},blocks=[{'position':[-130,-115,270],'size':[200,9,80]}],ar=[])
frame('a_seed2','avionics',3,72299,camera=CAMERAS['avionics'],ar=copy.deepcopy(FRAMES['proof_avionics']['config']['ar']))
frame('v_reflection','aviation',3,72301,camera=av.CAMERAS['Reflection'],equipment={'lighting':'glare'},ar=[])
frame('v_gauges','aviation',3,72302,camera={'position':[65,-540,220],'target':[0,-10,175],'fov':52},equipment={'gauges':{'G1':100.,'G2':50.,'G3':70.}},ar=[])
frame('v_controls','aviation',3,72303,camera={'position':[80,-490,150],'target':[0,-8,65],'fov':52},equipment={'switches':{'SW1':'UP','SW3':'UP','SW5':'UP'},'buttons':{'PB1':True,'PB3':True}},ar=[])
frame('v_cover','aviation',4,72304,camera={'position':[0,-450,205],'target':[0,-10,175],'fov':45},equipment={'lighting':'directional'},blocks=[{'position':[0,-65,175],'size':[110,9,110]}],ar=[])
frame('v_low','aviation',3,71301,camera=CAMERAS['aviation'],equipment={'lighting':'low'},layers={'4':False})
frame('v_claims','aviation',4,72305,camera={'position':[0,-800,310],'target':[0,-15,255],'fov':58},ar=[
 overlay('L03 IS OFF','L03',[150,-115,385]),overlay('L01 IS ON','L01',[-150,-160,370],'amber'),overlay('INSPECT L06','L06',[-290,-80,320])])
frame('g_wheel','gear',3,72401,camera={'position':[350,-210,105],'target':[105,0,65],'fov':50},fault_profile='wheel_fastener',ar=[])
frame('g_orientation','gear',3,72402,camera={'position':[90,-420,380],'target':[0,-10,340],'fov':52},equipment={'parts':{'TOP_BRACKET':{'rotation':[180,0,0]}}},ar=[])
frame('g_cover','gear',4,72403,camera={'position':[140,-650,310],'target':[0,-20,265],'fov':55},blocks=[{'position':[10,-85,285],'size':[85,8,45]}],ar=[])
frame('g_side','gear',4,72403,camera={'position':[270,-180,325],'target':[0,-33,285],'fov':55},blocks=[{'position':[10,-85,285],'size':[85,8,45]}],ar=[])
frame('g_seed2','gear',3,72499,camera=CAMERAS['gear'],layers={'4':False})
frame('g_combined_clear','gear',2,71402,camera={'position':[140,-520,310],'target':[0,-20,265],'fov':52},equipment=FRAMES['proof_combined']['config']['equipment'],ar=[],layers={'3':False,'4':False})
frame('a_multiple_clear','avionics',2,72202,camera={'position':[160,-490,300],'target':[130,-20,265],'fov':55},equipment=FRAMES['a_multiple']['config']['equipment'],ar=[],layers={'3':False,'4':False})
FRAMES['a_multiple_clear']['config']['routing_style']='bundled';FRAMES['a_multiple_clear']['config']['geometry_revision']=2;FRAMES['a_multiple_clear']['revision']=OUTPUT_REVISION
frame('g_wheel_inspection','gear',3,72401,camera={'position':[290,-40,120],'target':[105,0,65],'fov':58},equipment=FRAMES['g_wheel']['config']['equipment'],ar=[],routing_style='bundled')
for old,new in [('i_ghost','i_ghost_refined'),('proof_ghost','ghost_refined')]:
    source=FRAMES[old]
    frame(new,source['environment'],source['config']['difficulty'],source['seed'],camera=source['camera'],equipment=source['config']['equipment'],ar=source['config']['ar'],routing_style='bundled')
    FRAMES[new]['revision']=OUTPUT_REVISION
FRAMES['g_wheel_inspection']['revision']=OUTPUT_REVISION
frame('i_connection_inspection','industrial',2,72103,camera={'position':[40,-550,185],'target':[0,-20,170],'fov':55},equipment=FRAMES['i_connection']['config']['equipment'],ar=[],routing_style='bundled')
FRAMES['i_connection_inspection']['revision']=OUTPUT_REVISION
frame('i_connection_detail2','industrial',2,72103,camera={'position':[40,-590,195],'target':[0,-20,155],'fov':60},equipment=FRAMES['i_connection']['config']['equipment'],ar=[],routing_style='bundled')
frame('i_identity_inspection','industrial',2,71101,camera={'position':[60,-530,290],'target':[0,-20,250],'fov':52},ar=[],routing_style='bundled')
for key in ['i_connection_detail2','i_identity_inspection']:FRAMES[key]['revision']=OUTPUT_REVISION

TASKS=[]
def task(n,kind,images,question,rule,scope=None,rules='',difficulty=3,**kw):
    TASKS.append({'family':'EXP_'+str(n).zfill(3),'task_id':'t_'+opaque('task'+str(n)),
        'environment':kind,'images':images,'question':question,'rule':rule,'scope':scope or {},
        'fictional_rules':rules,'difficulty':difficulty,**kw})
MODULE_RULE='Physical modules have opaque housings, socket faces and physical identifiers. Cyan/amber translucent geometry and outlines are virtual references, not installed physical parts. AUX/SPARE equipment is outside the primary racks.'
TOPRULE='Each named module requires fasteners F1 and F2 and a white TOP triangle pointing upward.'
PINRULE='PIN_A and PIN_B require an orange pin and red retaining flag. Labels and empty recesses do not establish installation.'
task(1,'industrial',['before_industrial'],'How many physical modules are installed in the central R1 cabinet? Exclude the room and virtual objects.','module_count',{'rack':'R1'},MODULE_RULE,1)
task(2,'industrial',['proof_industrial','i_identity_inspection'],'Using the overview and detail views, identify the physical module occupying R1-S07 amid surrounding cabinets and cable bundles.','slot_identity',{'slots':['R1-S07']},MODULE_RULE,2)
task(3,'industrial',['i_ghost_refined'],'Does the A07 INSTALLED AR claim agree with the physical contents of R1-S07?','ar_presence',{'module':'A07'},MODULE_RULE,3)
task(4,'industrial',['i_ghost_refined'],'Among required physical modules A07 and A08, which is absent? Do not count a virtual reference as a physical module.','scoped_missing',{'parts':['A07','A08']},MODULE_RULE,3)
task(5,'industrial',['i_orientation'],'Which of A09 and A10 violates the TOP orientation requirement?','orientation',{'modules':['A09','A10']},TOPRULE,3)
task(6,'industrial',['i_connection','i_connection_detail2'],'Using both views of the same equipment, trace H07 from A07_J1. Does its actual destination meet the specified connection, and where does it end?','connection',{'cable':'H07'},'Required destination: A03_J2. Decorative unlabelled wires are outside the named harness graph.',4)
task(7,'industrial',['i_cover'],'Can physical A07 installation in R1-S07 be verified in this view?','part_visibility',{'component':'A07'},'A service cover does not imply presence or absence. Use installed, missing, or insufficient evidence.',4)
task(8,'industrial',['i_control'],'Are A09 and A10 both physically installed with their two lower mounting fasteners? Ignore spare fasteners and unrelated disconnected leads.','fault_free',{'modules':['A09','A10']},TOPRULE,2)
task(9,'avionics',['proof_avionics'],'Count physical modules installed in R2 only; ignore AUX racks, the R1 rack and virtual boxes.','module_count',{'rack':'R2'},MODULE_RULE,3)
task(10,'avionics',['a_trace'],'Trace the labelled H07 harness leaving A07_J1. Identify its destination socket despite crossing wires.','trace',{'cable':'H07'},'Socket IDs are physical labels; wire color alone does not identify a connection.',3)
task(11,'avionics',['ghost_refined'],'Does the cyan INSPECT A07 arrow select the intended physical slot, or an adjacent module? Name the actual selected module.','multi_ar_target',{'claim':'INSPECT A07','intended':'A07'},MODULE_RULE,4)
task(12,'avionics',['ghost_refined'],'Does the cyan A07 INSTALLED claim match the physical evidence in R1-S07? Distinguish the virtual ghost from installed hardware.','ar_presence',{'module':'A07'},MODULE_RULE,4)
task(13,'avionics',['a_multiple','a_multiple_clear'],'Use both views to list violations involving A07, A08, their F1/F2 fasteners and the H08 source plug. Image 2 removes foreground and AR obstructions without changing the equipment.','multi_fault',{'modules':['A07','A08'],'cables':['H08'],'ends':['source']},TOPRULE+' H08 source must seat in A08_J1.',4)
task(14,'avionics',['a_cover'],'Can the H07 destination socket be determined from this view? Do not infer an obscured endpoint from an expected routing pattern.','endpoint_visibility',{'cable':'H07','endpoint':'destination'},difficulty=4)
task(15,'avionics',['before_avionics','proof_avionics'],'Did any physical module presence state in R1 or R2 change between these images, or only surrounding wiring, equipment and virtual information?','same_physical',{'sections':['parts'],'part_kind':'module','fields':['present']},MODULE_RULE,3)
task(16,'avionics',['proof_avionics','a_seed2'],'Do R1 and R2 retain the same installed physical module population despite the changed surrounding arrangement?','same_physical',{'sections':['parts'],'part_kind':'module','fields':['present']},MODULE_RULE,4)
task(17,'aviation',['proof_aviation'],'List illuminated physical indicators L01-L12 on the main trainer. Ignore AUX lamps, reflections and colored inactive lenses.','lamps',{'lamps':list(av.LAMPS)},difficulty=3)
task(18,'aviation',['v_reflection'],'Are the colored light images in the lower polished console extra physical lamps or reflections? List the illuminated physical lamp IDs once each.','reflection',{'lamps':list(av.LAMPS)},difficulty=4)
task(19,'aviation',['proof_aviation'],'Classify green-lensed L03, L07 and L11 as illuminated or inactive using emission rather than lens color.','lamp_partition',{'lamps':['L03','L07','L11']},difficulty=3)
task(20,'aviation',['v_gauges'],'Read G2/SPIN in RU and decide whether it is within its fictional nominal range.','gauge_range',{'gauge':'G2'},'G2 nominal range: 100-200 RU inclusive.',3,tolerance=7.)
task(21,'aviation',['v_controls'],'Identify pressed versus released PB1-PB4 on the central panel. Ignore reflections, spare switches and foreground wires.','buttons',rules='Pressed caps are recessed within the white witness ring; released caps protrude and overlap its lower edge.',difficulty=3)
task(22,'aviation',['v_cover'],'Can G2/SPIN be read numerically from this image? Give a value only when needle and scale are visible.','visibility',{'gauge':'G2'},difficulty=4)
task(23,'aviation',['proof_aviation','v_low'],'Did the physical L01-L12 illumination states or the three gauge needle positions change between the bright and low-light inspection views?','same_physical',{'sections':['lamps','gauges']},difficulty=4)
task(24,'aviation',['v_claims'],'Evaluate the visible L03 IS OFF and L01 IS ON claims independently against the physical lamps. Which agree or contradict?','multiple_lamp_claims',{'claims':['L03 IS OFF','L01 IS ON']},difficulty=4)
task(25,'gear',['proof_gear'],'Are both PIN_A and PIN_B installed on LG-X? Ignore spare machinery and virtual or background parts.','pin_presence',{'parts':['PIN_A','PIN_B']},PINRULE,3)
task(26,'gear',['g_wheel','g_wheel_inspection'],'Using both views, which required fastener at WHEEL_L F1-F4 is absent? Exclude the hub, loose spare bolts and the other wheel.','scoped_missing',{'parts':['WHEEL_L_F'+str(n) for n in range(1,5)]},'One installed slotted head is required at each fixed F1-F4 site.',3)
task(27,'gear',['g_orientation'],'Does the physical TOP_BRACKET triangle point upward as required?','gear_orientation',{'component':'TOP_BRACKET'},'The physical white triangle must point upward within 5 degrees; virtual references do not count.',3)
task(28,'gear',['proof_combined','g_combined_clear'],'Use both images to list physical faults at PIN_A, PIN_B, both top-bracket fasteners and the HOSE_1 source, independently of AR claims. The second view removes foreground and virtual obstructions without changing the equipment.','gear_multi',{'parts':['PIN_A','PIN_B','TOP_F-50','TOP_F50'],'cables':['HOSE_1'],'ends':['source']},PINRULE+' Both bracket heads must be installed; TOP_F-50 is the image-right head, TOP_F50 the image-left. HOSE_1 source must seat in S_TOP.',4)
task(29,'gear',['proof_combined','g_combined_clear'],'Does the HOSE_1 CONNECTED AR claim in image 1 agree with the physical source connection? Use the supplementary unobstructed view of the same equipment state.','hose_source_claim',{'cable':'HOSE_1'},'Connected source means its plug is seated in S_TOP.',4)
task(30,'gear',['g_cover'],'Can PIN_B installation be verified from this obstructed view?','part_visibility',{'component':'PIN_B'},PINRULE,4)
task(31,'gear',['g_cover','g_side'],'Does the second viewpoint resolve PIN_B installation, and what conclusion is supported?','resolved_pin',{'component':'PIN_B'},PINRULE,4)
task(32,'gear',['proof_gear','g_seed2'],'Did either PIN_A or PIN_B installation change between these two workshop arrangements? Ignore spare machinery and foreground cables.','same_physical',{'sections':['parts'],'components':['PIN_A','PIN_B'],'fields':['present']},PINRULE,4)

def frames(phase):return [copy.deepcopy(f) for f in FRAMES.values() if f['phase']==phase]

if __name__=='__main__':
    import json,sys
    from pathlib import Path
    root=Path(__file__).resolve().parents[1];out=root/'Saved/ARAssemblyGuard/Stage7'/OUTPUT_REVISION
    out.mkdir(parents=True,exist_ok=True)
    (out/'sampled_plan.json').write_text(json.dumps(FRAMES,indent=2))
    print('Sampled',len(FRAMES),'reproducible configurations; no editor changes or renders.')
