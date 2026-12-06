"""Stage7 multidimensional extension: declared controls, not measured AI difficulty."""
import copy,math,random
from pathlib import Path
import stage7_factory as base
ROOT=Path(__file__).resolve().parents[1]
REVISION='Complexity_Revision_03'
OUT=ROOT/'Saved/ARAssemblyGuard/Stage7'/REVISION
DATA=ROOT/'Dataset/ComplexityExtension'/REVISION
ASSETS='/Game/ARAssemblyGuard/Stage7/'+REVISION
RENDER_LIMIT=64
DIMENSIONS=['physical_geometry','spatial_perspective','background_distraction','foreground_obstruction',
 'optical_interference','lighting','transparency_reflections','fine_detail','physical_virtual_confusion',
 'ar_registration','numerical','symbolic','logical','temporal','multi_image','surface_inspection',
 'similar_object_discrimination','multiple_faults','uncertainty']
LAYERS=['physical','background','foreground','optical','ar','camera']
# Offsets from the inspection region. Rear presets are restricted to the free-standing gear fixture.
VIEWS={
 'front':([0,-690,90],50,0),'left':([-380,-370,80],57,0),'right':([380,-370,80],57,0),
 'rear':([0,165,55],100,0),'front_left':([-240,-570,110],53,0),'front_right':([240,-570,110],53,0),
 'rear_left':([-190,150,70],90,0),'rear_right':([190,150,70],90,0),
 'elevated_front':([0,-480,350],58,0),'elevated_side':([320,-260,310],65,0),
 'top_down':([0,-12,480],58,0),'low':([30,-520,-165],58,0),
 'bottom_up':([70,-250,-190],85,0),'ground':([0,-680,-205],58,0),
 'close':([30,-270,35],47,0),'medium':([0,-680,80],55,0),'wide':([30,-1150,160],70,0),
 'offcentre':([200,-650,80],62,0),'tilted':([50,-650,100],55,12),
 'partial':([190,-230,45],42,0),'obstructed':([0,-650,70],55,0)}
SEQUENCES={
 'left_centre_right':['left','front','right'],'right_centre_left':['right','front','left'],
 'bottom_middle_top':['low','front','elevated_front'],'top_middle_bottom':['elevated_front','front','low'],
 'front_side_rear':['front','right','rear'],'wide_medium_close':['wide','medium','close'],
 'close_overview':['close','wide'],'clockwise':['front','left','rear','right','front'],
 'counterclockwise':['front','right','rear','left','front'],
 'obstructed_clear':['obstructed','front'],'clear_obstructed':['front','obstructed']}
OPTICS={
 'normal':{'ambient_factor':1,'key_factor':1,'exposure':-7},
 'low':{'ambient_factor':.025,'key_factor':.035,'exposure':-7},
 'near_dark':{'ambient_factor':.0001,'key_factor':.0001,'exposure':-10},
 'overexposed':{'ambient_factor':1,'key_factor':1,'exposure':-3},
 'underexposed':{'ambient_factor':1,'key_factor':1,'exposure':-11},
 'directional':{'ambient_factor':.025,'key_factor':.02,'inspection_lumens':170000,'source_width':6,'position':[-350,-170,430]},
 'side':{'ambient_factor':.08,'key_factor':.03,'inspection_lumens':190000,'source_width':18,'position':[350,-90,270]},
 'backlight':{'ambient_factor':.025,'key_factor':.02,'inspection_lumens':200000,'source_width':35,'position':[0,160,400]},
 'colored':{'ambient_factor':.12,'key_factor':.1,'inspection_lumens':150000,'source_width':60,'position':[100,-200,380],'color':[.1,1,.25]},
 'flashlight':{'ambient_factor':.01,'key_factor':.01,'inspection_lumens':85000,'source_width':8,'position':[-80,-180,230],'radius':260},
 'soft_shadow':{'ambient_factor':.1,'key_factor':.03,'inspection_lumens':160000,'source_width':180,'position':[-320,-180,400]},
 'glare':{'ambient_factor':.55,'key_factor':.5,'inspection_lumens':240000,'source_width':18,'position':[100,-150,400],'glare':True},
 'conflicting':{'ambient_factor':.15,'key_factor':.15,'inspection_lumens':120000,'source_width':20,'position':[-320,-120,320],'color':[1,.22,.08],'secondary':True}}

def camera(kind,name,target=None,distance_scale=1.,fov=None):
    if name not in VIEWS:raise ValueError(name)
    if name.startswith('rear') and kind!='gear':raise ValueError('Rear access is blocked by the cabinet/panel backing; use gear')
    target=target or ([0,0,205] if kind!='aviation' else [0,-20,205])
    offset,angle,roll=VIEWS[name];position=[round(a+b*distance_scale,3) for a,b in zip(target,offset)]
    if position[2]<8:position[2]=8.
    return {'position':position,'target':list(target),'fov':fov or angle,'roll':roll,'preset':name,
      'focal_length_36mm_equivalent':round(18/math.tan(math.radians((fov or angle)/2)),4)}

def sample(kind,seed,*,view='front',equipment=None,background='service_bay',foreground=False,
           optics='normal',ar=None,cover='none',surface='none',physical=None,layers=None,dimensions=None,camera_override=None):
    if kind not in base.CAMERAS:raise ValueError(kind)
    if optics not in OPTICS:raise ValueError(optics)
    if background not in ['service_bay','storage','neighbor_fault','none']:raise ValueError(background)
    if cover not in ['none','clear','frosted','overlap','opaque']:raise ValueError(cover)
    rng=random.Random(seed);enabled={k:True for k in LAYERS};enabled.update(layers or {})
    bgseed=rng.randrange(1,2**30)
    cam=camera_override or camera(kind,view)
    c=base.sample(kind,3,bgseed,routing_style='bundled',camera=cam,equipment=equipment,ar=ar or [],
        layers={'1':enabled['physical'],'2':enabled['background'] and background!='none','3':enabled['foreground'] and foreground,'4':enabled['ar'] and bool(ar)})
    # Contained routing stays dense without increasing wire count for higher reasoning demands.
    c['foreground_cable_count']=2 if foreground else 0
    return {'revision':REVISION,'seed':seed,'environment':kind,'base':c,'camera':cam,'layers':enabled,
       'background':{'layout':background,'seed':bgseed,'shelf_side':rng.choice([-1,1]),'spare_offset_cm':rng.uniform(-24,24),'warning_equipment':rng.choice(['AUX-01','AUX-02'])},
       'foreground':{'enabled':foreground,'tool_offset_cm':[rng.uniform(-20,20),0,rng.uniform(-10,10)]},
       'optics':{'preset':optics,**copy.deepcopy(OPTICS[optics])},'cover':cover,'surface':surface,
       'physical':copy.deepcopy(physical or {}),'complexity':{d:int((dimensions or {}).get(d,0)) for d in DIMENSIONS},
       'complexity_policy':'Intended challenge dimensions; no claim of empirically measured AI difficulty.'}

def registry():
    return {'revision':REVISION,'render_budget':RENDER_LIMIT,'dimensions':DIMENSIONS,'layers':LAYERS,
      'camera_presets':VIEWS,'camera_sequences':SEQUENCES,'optical_presets':OPTICS,
      'validation_policy':'A configurable preset is not a verified capability. See actual render and visual-review records.',
      'limitations':['Rear cabinet views intentionally rejected; backing hides internal components.',
       'World geometry and reference configurations are deterministic; Unreal Lumen/TAA pixels need not be bit-identical.',
       'No continuous motion inference from discrete image samples.','No certified electrical, aviation or structural diagnosis.']}
