"""Fictional Stage 5A specifications and deterministic demonstration configurations.
No Unreal dependency: scale mathematics can also be checked outside the editor.
"""
import copy, math
SEED=55001
LEVEL='/Game/ARAssemblyGuard/Stage5A/Prototype_Aviation_Instrumentation'
OWNER='ARAssemblyGuard.Stage5A.v1'
COLORS={'red':(1,.018,.006),'amber':(1,.27,.012),'green':(.025,1,.06),'blue':(.015,.17,1),'white':(.72,.86,1)}
LAMPS={f'L{i+1:02}':{'color':(['red','amber','green','blue']*3)[i] if i!=11 else 'white',
    'position':[145-(i%6)*58,-15,310-(i//6)*50]} for i in range(12)}
GAUGES={
 'G1':{'name':'FLUX','units':'FU','minimum':0.,'maximum':120.,'nominal':[40.,80.],'position':[120,-16,175]},
 'G2':{'name':'SPIN','units':'RU','minimum':0.,'maximum':300.,'nominal':[100.,200.],'position':[0,-16,175]},
 'G3':{'name':'THERM','units':'TU','minimum':-30.,'maximum':90.,'nominal':[10.,50.],'position':[-120,-16,175]}}
SWITCHES={f'SW{i+1}':[150-i*60,-16,83] for i in range(6)}
BUTTONS={f'PB{i+1}':[135-i*90,-17,30] for i in range(4)}
CAMERAS={
 'Overview':{'position':[0,-860,250],'target':[0,0,175],'fov':46},
 'Indicators':{'position':[0,-510,300],'target':[0,0,282],'fov':45},
 'Gauges':{'position':[0,-510,205],'target':[0,0,175],'fov':44},
 'Controls':{'position':[0,-490,150],'target':[0,-8,65],'fov':44},
 'Oblique':{'position':[330,-700,340],'target':[0,-10,180],'fov':50},
 'LowLight':{'position':[0,-860,250],'target':[0,0,175],'fov':46},
 'Reflection':{'position':[80,-470,350],'target':[0,-65,135],'fov':95}}
LIGHTING={
 'normal':{'ambient':26000.,'key':18000.,'inspection':0.,'glare':0.},
 'low':{'ambient':300.,'key':1000.,'inspection':0.,'glare':0.},
 'directional':{'ambient':3000.,'key':0.,'inspection':180000.,'glare':0.},
 'glare':{'ambient':18000.,'key':12000.,'inspection':0.,'glare':85000.}}
BASE={'seed':SEED,'lamps':{k:{'on':False,'brightness':1.} for k in LAMPS},
 'gauges':{'G1':60.,'G2':150.,'G3':30.},'switches':{k:'DOWN' for k in SWITCHES},
 'buttons':{k:False for k in BUTTONS},'lighting':'normal','exposure':-7.,
 'inspection_position':[-280,-220,330],'inspection_target':[0,0,160],
 'occlusion':False,'ar':{'arrow':False,'highlight':False,'instruction':False,'target':'L03','text':'INSPECT L03'},
 'camera_overrides':{}}
SELECTED=['L01','L03','L06','L08','L12']
MULTIPLE=['L01','L02','L03','L05','L06','L08','L09','L11','L12']
def config(active=(),**changes):
    c=copy.deepcopy(BASE)
    for k in active:c['lamps'][k]['on']=True
    for k,v in changes.items():
        if isinstance(v,dict) and isinstance(c.get(k),dict):c[k].update(v)
        else:c[k]=v
    return c
def angle_for_reading(uid,reading):
    g=GAUGES[uid]
    if not g['minimum']<=reading<=g['maximum']:raise ValueError('Gauge reading outside fictional scale')
    return -135.+270.*(reading-g['minimum'])/(g['maximum']-g['minimum'])
def reading_from_direction(uid,x,z):
    g=GAUGES[uid];angle=math.degrees(math.atan2(-x,z))
    if not -135.001<=angle<=135.001:raise ValueError('Needle outside scale sweep')
    return angle,g['minimum']+(angle+135.)/270.*(g['maximum']-g['minimum'])
BASELINES=[
 {'id':'AV_001','camera':'Overview','purpose':'All twelve colored lenses inactive','config':config()},
 {'id':'AV_002','camera':'Overview','purpose':'Five selected lamps active, other colored lenses inactive','config':config(SELECTED)},
 {'id':'AV_003','camera':'Overview','purpose':'Nine simultaneous active lamps, mixed switches and buttons','config':config(MULTIPLE,switches={'SW1':'UP','SW3':'UP','SW6':'UP'},buttons={'PB2':True})},
 {'id':'AV_004','camera':'LowLight','purpose':'Same equipment states as AV_003, low ambient light only','config':config(MULTIPLE,switches={'SW1':'UP','SW3':'UP','SW6':'UP'},buttons={'PB2':True},lighting='low')},
 {'id':'AV_005','camera':'Indicators','purpose':'Close inspection of lens colors, housings and active/inactive states','config':config(SELECTED)},
 {'id':'AV_006','camera':'Gauges','purpose':'Three analog needles at midscale','config':config(SELECTED)},
 {'id':'AV_007','camera':'Gauges','purpose':'Distinct readings G1=100, G2=50, G3=70 from physical needle angles','config':config(SELECTED,gauges={'G1':100.,'G2':50.,'G3':70.})},
 {'id':'AV_008','camera':'Controls','purpose':'Alternating UP/DOWN levers and depressed/released push buttons','config':config(switches={'SW1':'UP','SW3':'UP','SW5':'UP'},buttons={'PB1':True,'PB3':True})},
 {'id':'AV_009','camera':'Reflection','purpose':'Selected emissive lamps reflected in polished console, with bright glare','config':config(SELECTED,lighting='glare')},
 {'id':'AV_010','camera':'Reflection','purpose':'Matched reflection/glare control: identical lighting/camera, all lamps inactive','config':config(lighting='glare')},
 {'id':'AV_011','camera':'Oblique','purpose':'Directional inspection lighting, shadows and metallic geometry','config':config(SELECTED,lighting='directional')},
 {'id':'AV_012','camera':'Indicators','purpose':'Partial physical occlusion and independently enabled AR marker','config':config(SELECTED,occlusion=True,ar={'arrow':True,'highlight':True,'instruction':True})}]
FICTIONAL_RULES={
 'notice':'AVIATION-INSPIRED SYNTHETIC TRAINING FIXTURE. Not certified aircraft equipment; no operational aircraft procedures.',
 'lamp':'Lens color is fixed hardware. Active means emissive output plus linked point light enabled; color alone does not imply activation.',
 'gauge':'Single needle, linear 270 degree sweep, clockwise from -135 to +135 degrees relative to vertical. Values read back from actual actor up-vector.',
 'switch':'UP points toward the upper physical position mark; DOWN toward the lower mark. Switch position does not automatically change lamps.',
 'button':'Pressed caps move seven centimeters toward the faceplate; white witness collars distinguish travel.',
 'future_consistency_checks':['Fictional FLUX nominal 40-80 FU; SPIN nominal 100-200 RU; THERM nominal 10-50 TU.',
    'Optional training rule: SW1 UP requests L03 active; SW1 DOWN requests L03 inactive.',
    'Optional training rule: SW2 UP requests G1 within its fictional nominal band.',
    'Optional training rule: PB1 pressed requests L01 active. Other lamp states are unrelated unless explicitly specified.'],
 'scope':'These are documented configurable rules only. Stage5A generates demonstrations, not benchmark questions or AI evaluations.'}
