"""Infrastructure layout and explicit, independent simulated/display/AR states."""
import math
import unreal
import stage4_common as u
LEVEL='/Game/ARAssemblyGuard/Stage4C/Prototype_Electrical_Infrastructure'
OWNER='ARAssemblyGuard.Stage4C.v1'
POWER_CELLS={'T1':(-1070,345),'T2':(-830,345),'T3':(-1070,270),'T4':(-830,270)}
# Regions established from rendered inspection AND read-only LOD0 vertex positions.
# Cable sections are the four main hanger-to-hanger spans, not individual strands
# or the terminal loops. No imported geometry is split or hidden independently.
TARGETS={
 'T1_Housing':dict(actor='equipment_unit',equipment='T1',center=[-350,-106,100],width=70,height=100),
 'T1_UpperConnection':dict(actor='equipment_unit',equipment='T1',center=[-340,-94,195],width=30,height=32),
 'T1_UpperCable':dict(actor='equipment_unit',equipment='T1',center=[-345,-90,260],width=30,height=45),
 'T1_MountingBase':dict(actor='equipment_unit',equipment='T1',center=[-350,-100,12],width=100,height=20),
 'Support_P1':dict(actor='cable_structure',equipment='L1',center=[439,-83,155],width=28,height=160),
 'Support_P2':dict(actor='cable_structure',equipment='L1',center=[192,-83,155],width=28,height=160),
 'Support_P3':dict(actor='cable_structure',equipment='L1',center=[-52,-83,155],width=28,height=160),
 'Support_P4':dict(actor='cable_structure',equipment='L1',center=[472,68,110],width=28,height=150),
 'L1_HorizontalBeam':dict(actor='cable_structure',equipment='L1',center=[192,0,292],width=90,height=20),
 'Cable_Section_C1':dict(actor='cable_structure',equipment='L1',center=[375,4,235],width=75,height=45),
 'Cable_Section_C2':dict(actor='cable_structure',equipment='L1',center=[250,4,244],width=75,height=40),
 'Cable_Section_C3':dict(actor='cable_structure',equipment='L1',center=[120,4,236],width=75,height=45),
 'Cable_Section_C4':dict(actor='cable_structure',equipment='L1',center=[0,4,242],width=65,height=40),
 'T1_Status':dict(actor='local_t1_display',equipment='T1',center=[-515,-119,170],width=145,height=32),
 'L1_RestrictedWarning':dict(actor='local_l1_warning',equipment='L1',center=[320,-125,85],width=190,height=40),
}
for n in range(1,5):
    t=TARGETS['Support_P'+str(n)]
    TARGETS['Support_P%d_Base'%n]=dict(actor='cable_structure',equipment='L1',center=[t['center'][0],t['center'][1],8],width=55,height=16)

def line(s,uid,start,end,thickness=1):
    a=s.items[uid];v=unreal.Vector(*end)-unreal.Vector(*start)
    a.set_actor_location((unreal.Vector(*start)+unreal.Vector(*end))*.5,False,False)
    a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(v),False)
    a.set_actor_scale3d(unreal.Vector(thickness/100,thickness/100,v.length()/100))

def anchor_position(s,name):return u.xyz(s.items[name].get_actor_location())

def set_indicator(s,channel,value):
    if channel not in POWER_CELLS or value not in ('ENERGIZED','ISOLATED'):raise ValueError('Unknown simulated display state')
    for option in ('ENERGIZED','ISOLATED'):s.show('power_'+channel+'_'+option,option==value)

def displayed_indicators(s):
    values={}
    for ch in POWER_CELLS:
        visible=[v for v in ('ENERGIZED','ISOLATED') if not s.items['power_'+ch+'_'+v].get_editor_property('hidden')]
        values[ch]=visible[0] if len(visible)==1 else 'AMBIGUOUS'
    values['T1_health']='FAULT' if not s.items['health_fault'].get_editor_property('hidden') else 'NORMAL'
    values['access']='RESTRICTED AREA'
    values['emergency_stop']='ENGAGED'
    return values

def set_target(s,name):
    set_highlight(s,name);set_arrow(s,name);s.show('ar_target',True)

def set_highlight(s,name):
    t=TARGETS[name];x,y,z=anchor_position(s,name);y-=4;w=t['width'];h=t['height']
    # Independent marker meshes in front of equipment; mesh assets stay intact.
    for ix in (-1,1):
        for iz in (-1,1):
            length=min(12,w/3,h/3);hx=x+ix*(w/2-length/2);vz=z+iz*(h/2-length/2)
            s.items['target_h_%d_%d'%(ix,iz)].set_actor_location(unreal.Vector(hx,y,z+iz*h/2),False,False)
            s.items['target_v_%d_%d'%(ix,iz)].set_actor_location(unreal.Vector(x+ix*w/2,y,vz),False,False)
            s.items['target_h_%d_%d'%(ix,iz)].set_actor_scale3d(unreal.Vector(length/100,.01,.008))
            s.items['target_v_%d_%d'%(ix,iz)].set_actor_scale3d(unreal.Vector(.008,.01,length/100))

def set_arrow(s,name):
    t=TARGETS[name];x,y,z=anchor_position(s,name);y-=4
    tip=unreal.Vector(x+t['width']/2+2,y,z)
    start=tip+unreal.Vector(45,0,30);direction=(tip-start).normal()
    head=tip-direction*5
    a=s.items['target_arrow_head'];a.set_actor_location(head,False,False)
    a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(direction),False)
    a.set_actor_scale3d(unreal.Vector(.07,.07,.10))
    line(s,'target_arrow_shaft',u.xyz(start),u.xyz(tip-direction*10),1.1)

def instruction(s,text,equipment='T1',subtitle='AR / INSPECTION TARGET'):
    p=(-400,-155,395) if equipment=='T1' else (220,-140,395)
    for uid,z in [('target_instruction',p[2]),('target_identification',p[2]-27)]:
        s.items[uid].set_actor_location(unreal.Vector(p[0],p[1],z),False,False);s.show(uid,True)
    s.text_value('target_instruction_text',text);s.text_value('target_identification_text',subtitle)

def overlay(s,visible):
    for uid in ['ar_target','target_instruction','target_identification']:s.show(uid,visible)

def target_from_geometry(s):
    a=s.items['target_arrow_head'];tip=a.get_actor_location()+a.get_actor_up_vector()*5
    candidates={}
    for name,t in TARGETS.items():
        p=anchor_position(s,name);expected=unreal.Vector(p[0]+t['width']/2+2,p[1]-4,p[2])
        candidates[name]=(tip-expected).length()
    nearest=min(candidates,key=candidates.get)
    return (nearest if candidates[nearest]<5 else None),candidates

def setup(s):
    inv=u.read(u.SAVED/'Stage4B/static_mesh_inventory.json')
    s.imported('equipment_unit',inv['assets']['model_1']['asset_path'],(-350,0,0),1,0)
    scale=600/max(inv['assets']['model_2']['dimensions_at_scale_1_cm'])
    s.imported('cable_structure',inv['assets']['model_2']['asset_path'],(220,0,0),scale,90)
    s.mesh('ground',(0,0,-8),(4200,3000,16),'Concrete')
    s.mesh('background',(-300,450,520),(3000,14,1040),'Wall')
    s.mesh('equipment_plinth',(-350,0,-1),(180,240,5),'Backplate')
    # No engineered installation claim: this is a synthetic inspection set.
    s.sign('equipment_label','UNIT T1',(-350,-140,25),180,32,15)
    s.sign('structure_label','STRUCTURE L1',(220,-150,25),240,32,15)
    s.sign('simulation_notice','SYNTHETIC BENCHMARK / DISPLAY STATES ONLY',(-350,430,640),1100,45,21)
    for x in (-510,570):s.mesh('boundary_'+str(x),(x,-160,.8),(4,520,1),'Yellow')
    s.light('key',(-250,-500,800),(-300,0,200),130000,1000)
    s.light('fill',(650,-300,550),(0,0,180),60000,700)
    s.light('status_light',(-1100,-450,700),(-950,-50,260),50000,600)
    s.light('rim',(300,280,700),(0,0,160),50000,600)
    s.group('ar_target',(-350,-130,160))
    s.group('ar_highlight',parent='ar_target');s.group('ar_arrow',parent='ar_target')
    for ix in (-1,1):
        for iz in (-1,1):
            s.mesh('target_h_%d_%d'%(ix,iz),(0,0,0),(12,1,.8),'Cyan',parent='ar_highlight')
            s.mesh('target_v_%d_%d'%(ix,iz),(0,0,0),(.8,1,12),'Cyan',parent='ar_highlight')
    s.mesh('target_arrow_shaft',(-350,-135,380),(1,1,50),'Cyan','Cylinder',parent='ar_arrow')
    s.mesh('target_arrow_head',(-350,-135,336),(7,7,10),'Cyan','Cone',(180,0,0),'ar_arrow')
    s.sign('target_instruction','INSPECT T1 UPPER CABLE CONNECTION',(-400,-155,360),490,36,14,color=(30,235,255))
    s.sign('target_identification','AR / INSPECTION TARGET',(-400,-155,333),490,22,10)
    # A separate status board: text plus !, O, X symbols, not color alone.
    s.group('status_board',(-950,-45,240))
    s.mesh('status_backboard',(-950,-42,238),(525,12,425),'Paint',parent='status_board')
    s.sign('status_header','SIMULATED STATUS DISPLAYS',(-950,-51,414),500,31,17,parent='status_board')
    for ch,(x,z) in POWER_CELLS.items():
        s.mesh('power_'+ch+'_label_back',(x,-53,z+27),(135,2,18),'Black',parent='status_board')
        s.text('power_'+ch+'_label',ch+' / POWER',(x,-55,z+27),12,parent='status_board')
        for value,mat,symbol in (('ENERGIZED','Red','!'),('ISOLATED','Green','O')):
            s.sign('power_'+ch+'_'+value,symbol+'  '+value,(x,-57,z),216,40,14,mat,parent='status_board')
        set_indicator(s,ch,'ENERGIZED' if ch in ('T1','T3') else 'ISOLATED')
    s.mesh('health_1_label_back',(-1070,-53,219),(135,2,18),'Black',parent='status_board')
    s.mesh('health_2_label_back',(-830,-53,219),(135,2,18),'Black',parent='status_board')
    s.text('health_1_label','T1 / HEALTH',(-1070,-55,219),12,parent='status_board')
    s.text('health_2_label','T2 / HEALTH',(-830,-55,219),12,parent='status_board')
    s.sign('health_fault','!  FAULT',(-1070,-57,194),216,40,15,'Red',parent='status_board')
    s.sign('health_t1_normal','O  NORMAL',(-1070,-57,194),216,40,15,'Green',parent='status_board')
    s.show('health_t1_normal',False)
    s.sign('health_normal','O  NORMAL',(-830,-57,194),216,40,15,'Green',parent='status_board')
    s.mesh('warning_label_back',(-1070,-53,145),(205,2,16),'Black',parent='status_board')
    s.mesh('access_label_back',(-830,-53,145),(165,2,16),'Black',parent='status_board')
    s.text('warning_slot_label','W1 / REQUIRED WARNING',(-1070,-55,145),10,parent='status_board')
    for dx in (-110,110):s.mesh('warning_mount_v_'+str(dx),(-1070+dx,-55,116),(3,2,42),'Steel',parent='status_board')
    for dz in (-21,21):s.mesh('warning_mount_h_'+str(dz),(-1070,-55,116+dz),(220,2,3),'Steel',parent='status_board')
    s.sign('warning_caution','!  CAUTION',(-1070,-58,116),214,38,15,'Yellow',(24,24,24),'status_board')
    s.text('access_label','ACCESS DISPLAY',(-830,-55,145),10,parent='status_board')
    s.sign('restricted_sign','X  RESTRICTED AREA',(-830,-57,116),216,38,10.5,'Yellow',(24,24,24),'status_board')
    s.sign('emergency_stop','X  ESTOP ENGAGED',(-1070,-57,60),216,35,11,'Red',parent='status_board')
    s.sign('hazard_symbol','!  GENERAL HAZARD',(-830,-57,60),216,35,11,'Yellow',(24,24,24),'status_board')
    s.sign('ar_instruction','AR: POWER ENERGIZED',(-950,-64,480),525,44,19,color=(30,235,255))
    s.sign('ar_safety_warning','!  SIMULATED CAUTION',(-950,-64,532),525,37,17,'Yellow',(24,24,24))
    s.sign('status_confirmation','READ VISIBLE LABELS',(-950,-64,447),500,22,11)
    s.mesh('indicator_occluder',(-1070,-75,345),(236,9,49),'Backplate')
    s.show('indicator_occluder',False)
    setup_regions(s)
    set_target(s,'T1_UpperConnection')
    instruction(s,'INSPECT T1 UPPER CABLE CONNECTION')
    s.camera('Camera_Overview',(-300,-2450,850),(-300,0,255),48)
    s.camera('Camera_Equipment_Detail',(-650,-1100,400),(-400,0,190),44)
    s.camera('Camera_Cable_Structure',(500,-1250,530),(220,0,170),42)
    s.camera('Camera_Local_Status',(-450,-1250,410),(-430,-50,205),44)
    s.camera('Camera_Hazard_Indicators',(-950,-1500,300),(-950,-50,285),38)
    s.camera('Camera_AR_Verification',(650,-1500,650),(0,0,210),47)
    s.save()

def setup_regions(s):
    s.group('local_t1_display',(-515,-115,135))
    s.mesh('local_t1_panel',(-515,-112,143),(155,5,154),'Paint',parent='local_t1_display')
    s.mesh('local_t1_stand',(-515,-110,35),(7,7,70),'Steel',parent='local_t1_display')
    s.mesh('local_t1_foot',(-515,-110,3),(80,40,6),'Steel',parent='local_t1_display')
    s.sign('local_t1_header','T1 / SIMULATED DISPLAY',(-515,-117,204),150,22,9,parent='local_t1_display')
    s.sign('local_t1_power','! POWER ENERGIZED',(-515,-118,170),145,30,10,'Red',parent='local_t1_display')
    s.sign('local_t1_fault','! FAULT',(-515,-118,136),145,27,11,'Red',parent='local_t1_display')
    s.sign('local_t1_caution','! CAUTION',(-515,-118,105),145,26,10,'Yellow',(24,24,24),'local_t1_display')
    s.sign('local_t1_footer','TRAINING DISPLAY ONLY',(-515,-118,80),150,19,8,parent='local_t1_display')
    s.mesh('local_t1_occluder',(-515,-132,170),(155,8,36),'Backplate')
    s.show('local_t1_occluder',False)
    s.group('local_l1_warning',(320,-121,85))
    s.mesh('local_l1_stand',(320,-118,53),(6,6,106),'Steel',parent='local_l1_warning')
    s.mesh('local_l1_foot',(320,-118,2),(75,35,4),'Steel',parent='local_l1_warning')
    s.sign('local_l1_slot','L1 / W1 REQUIRED WARNING',(320,-124,119),190,20,9,parent='local_l1_warning')
    s.mesh('local_l1_frame',(320,-122,85),(198,3,46),'Steel',parent='local_l1_warning')
    s.sign('local_l1_restricted','X RESTRICTED AREA',(320,-125,85),190,40,12,'Yellow',(24,24,24),'local_l1_warning')
    s.sign('local_l1_footer','SYNTHETIC ZONE',(320,-124,54),190,20,9,parent='local_l1_warning')
    s.group('restricted_zone')
    for name,p,size in [('front',(217,-165,1),(635,4,2)),('rear',(217,145,1),(635,4,2)),
                        ('left',(-100,-10,1),(4,310,2)),('right',(535,-10,1),(4,310,2))]:
        s.mesh('zone_'+name,p,size,'Yellow',parent='restricted_zone')
    for name,t in TARGETS.items():
        s.group(name,t['center'],t['actor'])
        s.items[name].set_editor_property('tags',[s.owner,'AAG.ID:'+name,'AAG.Anchor','AAG.Equipment:'+t['equipment']])
    for n in range(1,5):
        p=TARGETS['Support_P'+str(n)]['center'];p=[p[0],p[1]-5,70 if n<4 else 135]
        s.sign('region_p'+str(n),'P'+str(n),p,32,24,14,parent='cable_structure')
        p=TARGETS['Cable_Section_C'+str(n)]['center'];p=[p[0],p[1]-6,p[2]-34]
        s.sign('region_c'+str(n),'C'+str(n),p,30,20,12,parent='cable_structure')
        s.mesh('region_c%d_leader'%n,(p[0],p[1],p[2]+17),(1,1,14),'White',parent='cable_structure')

def prepare_view(s,camera):
    """Hide unrelated set pieces only for detail captures; caller restores state."""
    status=['status_board','ar_instruction','ar_safety_warning','status_confirmation','indicator_occluder']
    equipment=['equipment_unit','equipment_label','local_t1_display','local_t1_occluder','ar_target','target_instruction','target_identification']
    structure=['cable_structure','structure_label','local_l1_warning','restricted_zone']
    hide=[]
    if camera=='Camera_Hazard_Indicators':hide=equipment+structure+['simulation_notice']
    elif camera in ('Camera_Equipment_Detail','Camera_Local_Status'):hide=status+structure+['simulation_notice']
    elif camera=='Camera_Cable_Structure':hide=status+equipment+['simulation_notice']
    elif camera=='Camera_AR_Verification':hide=status+['simulation_notice']
    for uid in hide:s.show(uid,False)
    if camera=='Camera_Cable_Structure':
        instruction(s,'INSPECT CABLE SECTION C1','L1');set_target(s,'Cable_Section_C1')
    elif camera=='Camera_Local_Status':
        instruction(s,'VERIFY THE DISPLAYED STATUS OF T1');set_target(s,'T1_Status')

def baseline_state():
    return {'simulated_equipment_state':{'T1':{'power':'ENERGIZED','health':'FAULT'},'T2':{'power':'ISOLATED','health':'NORMAL'},
             'T3':{'power':'ENERGIZED'},'T4':{'power':'ISOLATED'},'access':'RESTRICTED','emergency_stop':'ENGAGED'},
      'displayed_indicator_state':{'T1':'ENERGIZED','T2':'ISOLATED','T3':'ENERGIZED','T4':'ISOLATED','T1_health':'FAULT','T2_health':'NORMAL','access':'RESTRICTED AREA'},
      'ar_instruction_state':{'instruction':'POWER ENERGIZED','target_instruction':'INSPECT T1 UPPER CABLE CONNECTION','target_id':'T1_UpperConnection','warning_visible':True},
      'interpretation':'Synthetic display-state benchmark only. No inference of real electrical safety or engineering approval.'}
