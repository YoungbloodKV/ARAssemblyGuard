"""Targeted R2 cable containment, mounted terminations and clearer labels."""
import unreal
import stage4_common as u
import stage5_aviation as av
import stage7_geometry as geo

def build(s,kind):
    p='f7_refined_routes';s.group(p,parent='f7_layer2')
    width={'industrial':200,'avionics':460,'aviation':420,'gear':290}[kind]
    for side in [-1,1]:
        x=side*(width/2+14)
        s.mesh(p+'_vertical'+str(side),(x,-35,195),(12,18,350),'Panel',parent=p)
        for z in [30,110,190,270,350]:s.mesh(p+'_strap%s_%s'%(side,z),(x,-48,z),(27,4,4),'Rim',parent=p)
        s.mesh(p+'_junction'+str(side),(x,-35,362),(35,30,25),'MachineTan',parent=p)
        s.sign(p+'_plate'+str(side),'SERVICE BUS',(x,-52,365),32,10,3,'Rubber',parent=p)
    s.mesh(p+'_tray',(0,90,410),(900,42,6),'Panel',parent=p)
    for y in [70,110]:s.mesh(p+'_traywall'+str(y),(0,y,420),(900,3,24),'Rim',parent=p)
    for x in range(-420,421,60):s.mesh(p+'_rung'+str(x),(x,90,415),(3,40,4),'Rim',parent=p)
    for n in range(28):
        for end in ['a','b']:av.cylinder(s,p+'_port'+str(n)+end,(0,0,0),4.5,4,'Rim',p)
    for uid,a in s.items.items():
        if uid.endswith('_id') and len(uid)==6 and uid[0] in 'AB' and uid[1:3].isdigit():
            c=a.get_component_by_class(unreal.TextRenderComponent)
            if c:c.set_world_size(8.5)

def layout(s,kind,c):
    p='f7_refined_routes';enabled=c.get('routing_style')=='bundled' and c['layers']['2'];s.show(p,enabled)
    if not enabled:return
    width={'industrial':200,'avionics':460,'aviation':420,'gear':290}[kind]
    racks=c.get('object_selection',{}).get('racks',[0,1,2,3])
    for n,d in enumerate(c['decorative_cables']):
        side=1 if n%2 else -1
        if n<20:
            x=side*(width/2+8+(n//2)*1.2);pts=[[x,-49,357],[x+side*2,-53,290],[x+side*1,-51,95],[x,-49,28]]
        elif n<28:
            z=130+(n-20)*26;endz=130+((n*3)%8)*26
            sag=12+c.get('routing_slack_cm',12)
            pts=[[-width/2-14,-49,z],[-width*.25,-65,z-sag],[width*.25,-62,endz-sag],[width/2+14,-49,endz]]
        else:
            a=racks[n%len(racks)];b=racks[(n+1)%len(racks)];unit=n%6;unit2=(n+3)%6
            start=u.xyz(s.items['f7_rack%s_unit%s_socket-15'%(a,unit)].get_actor_location())
            end=u.xyz(s.items['f7_rack%s_unit%s_socket15'%(b,unit2)].get_actor_location())
            height=425+(n%5)*2.2+c.get('routing_slack_cm',12)*.2;dy=(n%4)*2
            pts=[start,[start[0],65+dy,height],[end[0],95+dy,height],end]
        geo.curve(s,'f7_decor'+str(n),pts,d['diameter'],d['material'],'f7_layer2',False)
        if n<28:
            for end,point in [('a',pts[0]),('b',pts[-1])]:
                uid=p+'_port'+str(n)+end;s.items[uid].set_actor_location(unreal.Vector(*point),False,False);s.show(uid,d['enabled'])
    # The foreground loom remains independent and intentionally crosses sight lines.
