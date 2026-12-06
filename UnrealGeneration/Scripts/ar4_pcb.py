"""Compact fictional PCB fixture, independent physical actors and pad references."""
import unreal
import stage5_aviation as av
def text(s,uid,value,p,size,parent):
    a=s.text(uid,value,p,size,parent=parent);a.set_actor_rotation(unreal.Rotator(pitch=90,yaw=-90),False)
def build(s):
    s.group('y4_physical',parent='f7_layer1');s.group('PCB',(300,0,110),'y4_physical')
    s.mesh('PCB_board',(300,0,110),(230,160,4),'WireGreen',parent='PCB')
    for x in [195,405]:
        for y in [-68,68]:s.mesh('PCB_standoff_%s_%s'%(x,y),(x,y,104),(7,7,10),'Rim','Cylinder',parent='PCB')
    text(s,'PCB_title','PCB-X / FICTIONAL',(300,69,113),8,'PCB')
    for n,(x,y) in enumerate([(250,25),(350,25),(250,-30),(350,-30)],1):
        uid='PCB_U'+str(n);s.group(uid,(x,y,117),'PCB');s.mesh(uid+'_case',(x,y,117),(45,24,8),'Rubber',parent=uid)
        s.mesh(uid+'_orientation_dot',(x-16,y+7,121.5),(4,4,1),'WireIvory','Sphere',parent=uid)
        text(s,uid+'_label','U'+str(n),(x,y-22,113),7,'PCB')
        s.mesh(uid+'_fixed_mark',(x-24,y+19,113),(4,4,1),'White','Cone',parent='PCB')
        for j in range(8):
            px=x-15+(j%4)*10 if j<4 else x+15-(j%4)*10;py=y+(17 if j<4 else -17);pin=uid+'_pin'+str(j+1)
            s.mesh(pin+'_pad',(px,py,113),(6,8,1),'XMetal',parent='PCB')
            s.mesh(pin,(px,py,115),(3,10,3),'Rim',parent=uid)
            text(s,pin+'_pad_id',str(j+1),(px,py+(8 if j<4 else -8),113),3,'PCB')
    for n in range(6):
        x=210+n*36;uid='PCB_R'+str(n+1);s.group(uid,(x,48,116),'PCB');s.mesh(uid+'_body',(x,48,116),(18,7,5),'XIvory',parent=uid)
        for dx in [-10,10]:s.mesh(uid+'_end'+str(dx),(x+dx,48,115),(5,8,4),'Rim',parent=uid)
        text(s,uid+'_label','R'+str(n+1),(x,58,113),5,'PCB')
    for n in range(4):
        x=220+n*53;uid='PCB_C'+str(n+1);s.group(uid,(x,-62,119),'PCB');s.mesh(uid+'_can',(x,-62,119),(13,13,14),'MachineBlue','Cylinder',parent=uid)
        s.mesh(uid+'_polarity',(x-5,-62,119),(2,10,12),'White',parent=uid)
        text(s,uid+'_label','C'+str(n+1),(x,-76,113),5,'PCB')
    for n,x in enumerate([192,408],1):
        uid='PCB_J'+str(n);s.group(uid,(x,0,120),'PCB');s.mesh(uid+'_housing',(x,0,120),(15,45,15),'Rubber',parent=uid)
        for j in range(4):s.mesh(uid+'_pin'+str(j+1),(x, -15+j*10,129),(3,3,5),'Rim',parent=uid)
        text(s,uid+'_label','J'+str(n),(x,31,113),6,'PCB')
    s.mesh('PCB_bridge',(260,42,114),(13,3,2),'XMetal',parent='PCB')
    for n,x in enumerate([285,315],1):
        uid='PCB_D'+str(n);s.group(uid,(x,-3,117),'PCB');s.mesh(uid+'_body',(x,-3,117),(16,7,6),'Rubber',parent=uid)
        s.mesh(uid+'_band',(x+5,-3,120),(3,7,1),'WireIvory',parent=uid);text(s,uid+'_id','D'+str(n),(x,-14,113),4,'PCB')
        s.mesh('PCB_LED'+str(n),(x,10,116),(7,7,7),'BGGreen' if n==1 else 'BGRed','Sphere',parent='PCB')
    for x in [195,405]:
        for y in [-68,68]:s.mesh('PCB_mount_%s_%s'%(x,y),(x,y,112.5),(8,8,1),'Rubber','Cylinder',parent='PCB')
    for n,(a,b) in enumerate([((235,42,113),(235,35,113)),((235,35,113),(205,35,113)),((205,35,113),(205,-15,113)),((205,-15,113),(192,-15,113))]):
        av.line(s,'PCB_trace_T1_'+str(n),a,b,1.4,'WireOchre','PCB')
    s.show('PCB_bridge',False);s.show('PCB',False)

def apply(s,cfg):
    active=cfg.get('pcb_active',False);s.show('PCB',active)
    if not active:return
    s.show('PCB_bridge',cfg.get('pcb_bridge',False))
    for uid,d in cfg.get('physical',{}).items():
        if not uid.startswith('PCB_'):continue
        if 'present' in d:s.show(uid,d['present'])
        # Transform controls are already applied by the generic physical layer.

def measure(s,u):
    ids=['PCB_U'+str(n) for n in range(1,5)]+['PCB_C'+str(n) for n in range(1,5)]+['PCB_D1','PCB_D2','PCB_J1','PCB_J2','PCB_bridge','PCB_U1_pin3_pad','PCB_U1_pin4_pad']+['PCB_U1_pin'+str(n) for n in range(1,9)]
    return {uid:{'present':not s.items[uid].get_editor_property('hidden'),'position_cm':u.xyz(s.items[uid].get_actor_location()),
       'rotation_degrees':u.rr(s.items[uid].get_actor_rotation()),'scale':u.xyz(s.items[uid].get_actor_scale3d())} for uid in ids}
