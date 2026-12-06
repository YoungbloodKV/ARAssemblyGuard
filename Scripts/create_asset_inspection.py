"""Stage 4B inspection level and three real rendered captures."""
import sys
from pathlib import Path
import unreal
sys.path.insert(0,str(Path(unreal.Paths.project_dir())/'Scripts'))
import stage4_common as u
u.release()
inventory=u.read(u.SAVED/'Stage4B/static_mesh_inventory.json')
s=u.Scene('/Game/ARAssemblyGuard/Stage4B/Prototype_Asset_Inspection','ARAssemblyGuard.Stage4B.v1')
unreal._aag4_scene=s
s.imported('equipment_unit',inventory['assets']['model_1']['asset_path'],(-350,0,0),1,0)
scale=600/max(inventory['assets']['model_2']['dimensions_at_scale_1_cm'])
s.imported('cable_structure',inventory['assets']['model_2']['asset_path'],(220,0,0),scale,90)
s.mesh('inspection_floor',(0,0,-6),(3000,2600,12),'Concrete')
s.mesh('inspection_backdrop',(0,450,500),(2400,12,1000),'Wall')
s.sign('model_1_label','MODEL 1',(-350,-140,25),180,32,13)
s.sign('model_2_label','MODEL 2',(220,-150,25),220,32,13)
s.light('key',(0,-450,650),(0,0,140),90000,800)
s.light('fill',(-700,-100,400),(0,0,150),45000,600)
s.light('rim',(650,250,650),(0,0,150),60000,600)
s.camera('Camera_Overview',(650,-1500,650),(0,0,155),47)
s.camera('Camera_Model1_Detail',(-650,-850,400),(-350,0,150),42)
s.camera('Camera_Model2_Detail',(500,-1150,530),(220,0,140),42)
s.save()
placements={}
for uid in ('equipment_unit','cable_structure'):
    a=s.items[uid];c,e=a.get_actor_bounds(False,False)
    placements[uid]={'location_cm':u.xyz(a.get_actor_location()),'rotation_degrees':list(u.rr(a.get_actor_rotation())),
      'scale':u.xyz(a.get_actor_scale3d()),'world_bounds_center_cm':u.xyz(c),'world_bounds_extent_cm':u.xyz(e),
      'hierarchy':'one StaticMeshActor with one StaticMeshComponent; no independent imported subpart actors'}
u.write(u.SAVED/'Stage4B/actor_placements.json',placements)
u.Captures(s,[{'file':name+'.png','camera':camera} for name,camera in
 [('Inspection_Overview','Camera_Overview'),('Model1_Detail','Camera_Model1_Detail'),('Model2_Detail','Camera_Model2_Detail')]],u.SAVED/'Stage4B')
