"""Owned procedural workshop geometry, spline cables and translucent AR layers."""
import math
import unreal
import stage4_common as u
import stage5_aviation as av

OWNER='ARAssemblyGuard.Stage7.Revision02'
ASSETS='/Game/ARAssemblyGuard/Stage7/Revision_02'

def materials(s):
    eal=unreal.EditorAssetLibrary;mel=unreal.MaterialEditingLibrary
    eal.make_directory(ASSETS+'/Materials')
    parent_path=ASSETS+'/Materials/M_Surface'
    if not eal.does_asset_exist(parent_path):
        base=eal.duplicate_asset('/Game/ARAssemblyGuard/Stage5A/Materials/M_Surface',parent_path)
        eal.set_metadata_tag(base,'AAGOwner',OWNER)
        base.set_editor_property('used_with_spline_meshes',True)
        mel.recompile_material(base);assert eal.save_loaded_asset(base)
    else:base=unreal.load_asset(parent_path)
    assert eal.get_metadata_tag(base,'AAGOwner')==OWNER
    for name,color,rough,metal,glow in [
        ('WireBlack',(.018,.022,.026),.7,0,0),('WireBlue',(.015,.09,.18),.55,0,0),
        ('WireOchre',(.38,.22,.045),.6,0,0),('WireIvory',(.57,.52,.41),.7,0,0),
        ('WireGreen',(.045,.16,.10),.6,0,0),('MachineBlue',(.035,.12,.16),.45,.45,0),
        ('MachineTan',(.23,.21,.15),.6,.35,0),('BGRed',(.85,.02,.008),.3,0,180),
        ('BGGreen',(.025,.7,.09),.3,0,150),('BGAmber',(1,.3,.01),.3,0,150),
        ('VirtualCyan',(.015,.65,1),.4,0,110),('VirtualAmber',(1,.4,.025),.4,0,90)]:
        path=ASSETS+'/Materials/MI_'+name;m=unreal.load_asset(path) if eal.does_asset_exist(path) else None
        if not m:
            m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_'+name,ASSETS+'/Materials',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
            eal.set_metadata_tag(m,'AAGOwner',OWNER)
        assert eal.get_metadata_tag(m,'AAGOwner')==OWNER
        mel.set_material_instance_parent(m,base)
        mel.set_material_instance_vector_parameter_value(m,'Tint',unreal.LinearColor(*color,1))
        for key,value in [('Roughness',rough),('Metallic',metal),('Glow',glow),('AlbedoScale',1.)]:mel.set_material_instance_scalar_parameter_value(m,key,value)
        mel.update_material_instance(m);assert eal.save_loaded_asset(m);s.materials[name]=m
    for name,color in [('GhostCyan',(.02,.8,1)),('GhostAmber',(1,.5,.03))]:
        path=ASSETS+'/Materials/M_'+name
        if eal.does_asset_exist(path):m=unreal.load_asset(path);assert eal.get_metadata_tag(m,'AAGOwner')==OWNER
        else:
            m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_'+name,ASSETS+'/Materials',unreal.Material,unreal.MaterialFactoryNew())
            eal.set_metadata_tag(m,'AAGOwner',OWNER);m.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT)
            m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('two_sided',True)
            c=mel.create_material_expression(m,unreal.MaterialExpressionConstant3Vector);c.set_editor_property('constant',unreal.LinearColor(*(v*14 for v in color),1))
            o=mel.create_material_expression(m,unreal.MaterialExpressionConstant);o.set_editor_property('r',.10)
            assert mel.connect_material_property(c,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
            assert mel.connect_material_property(o,'',unreal.MaterialProperty.MP_OPACITY)
            mel.recompile_material(m);assert eal.save_loaded_asset(m)
        s.materials[name]=m

def curve(s,uid,points,diameter,mat,parent,create=True):
    if create:s.group(uid,parent=parent)
    pts=[unreal.Vector(*p) for p in points]
    tangents=[pts[1]-pts[0]]+[(pts[n+1]-pts[n-1])*.5 for n in range(1,len(pts)-1)]+[pts[-1]-pts[-2]]
    for n in range(len(pts)-1):
        name=uid+'_'+str(n)
        a=s.actor(name,unreal.SplineMeshActor,(0,0,0),parent=uid) if create else s.items[name]
        c=a.get_component_by_class(unreal.SplineMeshComponent)
        c.set_static_mesh(s.shapes['Cylinder']);c.set_material(0,s.materials[mat])
        c.set_forward_axis(unreal.SplineMeshAxis.Z,False)
        c.set_start_scale(unreal.Vector2D(diameter/100,diameter/100),False);c.set_end_scale(unreal.Vector2D(diameter/100,diameter/100),False)
        c.set_start_and_end(pts[n],tangents[n],pts[n+1],tangents[n+1],True)

def line(s,uid,a,b,d,mat,parent):return av.line(s,uid,a,b,d,mat,parent)

def rack(s,uid,p,mat,parent):
    x,y,z=p;s.group(uid,p,parent)
    s.mesh(uid+'_back',(x,y+42,z+195),(130,8,360),mat,parent=uid)
    for dx in [-68,68]:s.mesh(uid+'_post'+str(dx),(x+dx,y+10,z+190),(6,82,380),'Rim',parent=uid)
    for h in [10,105,200,295,380]:s.mesh(uid+'_shelf'+str(h),(x,y+5,z+h),(140,95,6),'Panel',parent=uid)
    for n in range(6):
        xx=x+(-34 if n%2 else 34);zz=z+55+(n//2)*95;f=uid+'_unit'+str(n)
        s.mesh(f,(xx,y,zz),(59,68,70),mat,parent=uid)
        s.sign(f+'_label','AUX '+str(n+1),(xx,y-36,zz+22),52,10,5,'Rubber',parent=uid)
        for dx in [-15,15]:
            av.cylinder(s,f+'_socket'+str(dx),(xx+dx,y-39,zz-12),13,5,'Rim',uid)
            av.cylinder(s,f+'_hole'+str(dx),(xx+dx,y-42,zz-12),8,3,'Rubber',uid)
        av.cylinder(s,f+'_lens',(xx-18,y-40,zz+8),6,4,['BGGreen','BGRed','BGAmber'][n%3],uid)
        for j in range(3):s.mesh(f+'_vent'+str(j),(xx+10,y-38,zz+5-j*5),(22,1.5,1.2),'Rubber',parent=uid)
    s.sign(uid+'_title','AUXILIARY / '+uid[-1],(x,y-40,z+360),124,14,7,'Rubber',parent=uid)

def build(s,kind,layout,cables):
    for n in range(1,5):s.group('f7_layer'+str(n))
    p2='f7_layer2';p3='f7_layer3';p4='f7_layer4'
    for n,r in enumerate(layout['racks']):rack(s,'f7_rack'+str(n),r['position'],r['variant'],p2)
    # Structural wall services occupy depth behind the equipment, not the target surface.
    for x in [-590,-190,190,590]:s.mesh('f7_column'+str(x),(x,225,220),(12,20,470),'Rim',parent=p2)
    for z in [30,400,465]:s.mesh('f7_crossmember'+str(z),(0,220,z),(1250,12,9),'Panel',parent=p2)
    for n in range(5):
        z=390+n*12;line(s,'f7_pipe'+str(n),(-590,195,z),(590,195,z),6 if n<3 else 3,'Rim',p2)
        for x in [-500,-250,0,250,500]:s.mesh('f7_clamp_%s_%s'%(n,x),(x,190,z),(5,18,12),'Panel',parent=p2)
    for x in [-500,500]:
        line(s,'f7_duct'+str(x),(x,155,110),(x,155,430),36,'Rim',p2)
        for z in [130,190,250,310,370]:av.cylinder(s,'f7_ductjoint_%s_%s'%(x,z),(x,155,z),39,5,'Panel',p2)
    for n,sgn in enumerate([-1,1]):
        x=sgn*330;uid='f7_bench'+str(n)
        s.group(uid,(x,-25,0),p2);s.mesh(uid+'_top',(x,-25,92),(160,105,8),'Rim',parent=uid)
        for dx in [-65,65]:
            for y in [-65,20]:s.mesh(uid+'_leg_%s_%s'%(dx,y),(x+dx,y,42),(8,8,90),'Panel',parent=uid)
        s.mesh(uid+'_toolbox',(x+35,-20,113),(64,40,32),'MachineBlue',parent=uid)
        for j in range(3):s.mesh(uid+'_drawer'+str(j),(x+35,-42,105+j*8),(55,2,1.8),'Rim',parent=uid)
        for j in range(5):
            line(s,uid+'_tool'+str(j),(x-60+j*14,-50,100),(x-50+j*14,-15,100),2.5,'Rim',uid)
            av.cylinder(s,uid+'_sparebolt'+str(j),(x-60+j*13,-55,103),7,9,'Rim',uid)
        # Real coiled spare leads on the benchtop, unrelated to the connection graph.
        pts=[]
        for j in range(13):
            th=j*math.pi/3;rad=25+j*.5;pts.append([x+rad*math.cos(th),-10+rad*math.sin(th),99+j*.4])
        curve(s,uid+'_coil',pts,2.2,'WireBlack',uid)
        mx=sgn*480;s.group('f7_machine'+str(n),(mx,30,0),p2)
        s.mesh('f7_machinebase'+str(n),(mx,30,30),(135,100,60),'MachineTan',parent='f7_machine'+str(n))
        av.cylinder(s,'f7_motor'+str(n),(mx,10,100),75,90,'MachineBlue','f7_machine'+str(n))
        for j in range(7):av.cylinder(s,'f7_motorfin_%s_%s'%(n,j),(mx,20+j*10,100),78,3,'Rim','f7_machine'+str(n))
        av.cylinder(s,'f7_sparewheel'+str(n),(mx+sgn*30,-20,55),85,20,'Rubber','f7_machine'+str(n))
        av.cylinder(s,'f7_sparehub'+str(n),(mx+sgn*30,-32,55),40,7,'Rim','f7_machine'+str(n))
    for n,c in enumerate(layout['decorative_cables']):
        curve(s,'f7_decor'+str(n),c['points'],c['diameter'],c['material'],p2)
        end=c['points'][0]
        if n%4==0:
            av.cylinder(s,'f7_dsocket'+str(n),end,5,5,'Rim',p2)
            s.mesh('f7_tie'+str(n),(end[0],end[1]-2,end[2]-30),(12,3,2),'WireIvory',parent=p2)
    for n in range(8):
        z=120+n*24;pts=[[-290,-165,z+80],[-150,-200,z+10],[120,-170,z-30],[280,-110,z]]
        curve(s,'f7_frontwire'+str(n),pts,2.8 if n%3 else 5.,'WireBlack' if n%2 else 'WireIvory',p3)
    s.group('f7_foreground',parent=p3)
    s.mesh('f7_carttop',(225,-210,77),(145,80,8),'MachineBlue',parent='f7_foreground')
    for dx in [-55,55]:s.mesh('f7_cartleg'+str(dx),(225+dx,-210,30),(7,60,85),'Panel',parent='f7_foreground')
    s.mesh('f7_cartmodule',(245,-205,115),(70,52,65),'MachineTan',parent='f7_foreground')
    s.sign('f7_cartlabel','SPARE / OUT OF SCOPE',(245,-234,124),90,16,5,'Rubber',parent='f7_foreground')
    for x in [-18,18]:av.cylinder(s,'f7_cartsocket'+str(x),(245+x,-235,105),11,5,'Rim','f7_foreground')
    s.mesh('f7_frontpost',(-235,-160,165),(10,10,330),'Rim',parent=p3)
    for n in range(3):
        q='f7_cover'+str(n);s.group(q,parent=p3);s.mesh(q+'_body',(0,-100,200),(100,8,100),'Panel',parent=q)
        s.text(q+'_text','SERVICE COVER',(0,-106,200),8,parent=q);s.show(q,False)
    for n in range(4):
        q='f7_ar'+str(n);s.group(q,parent=p4)
        s.sign(q+'_banner','VIRTUAL INSTRUCTION',(0,-120,380),235,25,11,'Rubber',(100,240,255),q)
        for axis in [0,2]:
            for sign in [-1,1]:s.mesh(q+'_box%s%s'%(axis,sign),(0,0,0),(80,1,1.1) if axis==2 else (1.1,1,50),'VirtualCyan',parent=q)
        line(s,q+'_leader',(0,0,0),(0,0,10),1.3,'VirtualCyan',q)
        s.mesh(q+'_head',(0,0,0),(6,6,12),'VirtualCyan','Cone',parent=q)
        s.mesh(q+'_ghost',(0,0,0),(76,54,43),'GhostCyan',parent=q)
        s.items[q+'_ghost'].static_mesh_component.set_cast_shadow(False)
        s.text(q+'_ghostlabel','VIRTUAL REFERENCE',(0,0,0),5,(100,240,255),q)
        s.show(q,False)
    s.light('f7_overhead',(-320,-150,490),(0,100,140),28000,120)
    s.light('f7_rimlight',(420,150,400),(0,0,200),18000,90)
    for uid in ['f7_overhead','f7_rimlight']:
        rule=unreal.AttachmentRule.KEEP_WORLD;s.items[uid].attach_to_actor(s.items[p2],'',rule,rule,rule,False)
    s.camera('f7_camera',(0,-1000,300),(0,0,180),58)
    for uid in cables:curve(s,'f7_main_'+uid,[[0,0,0],[0,0,10],[10,0,10],[10,0,20]],2.2,'WireOchre','f7_layer1')

def set_overlay(s,n,c):
    q='f7_ar'+str(n);s.show(q,True);target=s.items[c['target']].get_actor_location();x,y,z=u.xyz(target);y-=65
    color='VirtualCyan' if c['color']=='cyan' else 'VirtualAmber';ghost='GhostCyan' if c['color']=='cyan' else 'GhostAmber'
    for axis in [0,2]:
        for sign in [-1,1]:
            a=s.items[q+'_box%s%s'%(axis,sign)];a.set_actor_location(unreal.Vector(x+sign*40 if axis==0 else x,y,z+sign*25 if axis==2 else z),False,False);a.static_mesh_component.set_material(0,s.materials[color])
    banner=unreal.Vector(*c['banner']);s.items[q+'_banner'].set_actor_location(banner,False,False);s.text_value(q+'_banner_text',c['text'])
    start=banner+unreal.Vector(0,0,-15);tip=target+unreal.Vector(*c.get('tip_offset_cm',[43,-65,0]));v=tip-start;d=v.normal()
    a=s.items[q+'_leader'];a.set_actor_location((start+tip-d*10)*.5,False,False);a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(v),False);a.set_actor_scale3d(unreal.Vector(.013,.013,max(v.length()-10,1)/100));a.static_mesh_component.set_material(0,s.materials[color])
    a=s.items[q+'_head'];a.set_actor_location(tip-d*6,False,False);a.set_actor_rotation(unreal.MathLibrary.make_rot_from_z(d),False);a.static_mesh_component.set_material(0,s.materials[color])
    g=s.items[q+'_ghost'];pos=target+unreal.Vector(*c['ghost_offset']);g.set_actor_location(pos,False,False);g.static_mesh_component.set_material(0,s.materials[ghost])
    if c['target'].startswith('PIN'):g.set_actor_scale3d(unreal.Vector(.2,.2,.15))
    elif c['target']=='TOP_BRACKET':g.set_actor_scale3d(unreal.Vector(1.5,.35,.18))
    else:g.set_actor_scale3d(unreal.Vector(.76,.54,.43))
    s.show(q+'_ghost',c['ghost']);s.items[q+'_ghostlabel'].set_actor_location(pos+unreal.Vector(0,-35,-28),False,False);s.show(q+'_ghostlabel',c['ghost'])
