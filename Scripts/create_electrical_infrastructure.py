"""Stage 4C only. Requires verified Stage 4B inspection."""
import sys,importlib
from pathlib import Path
import unreal
sys.path.insert(0,str(Path(unreal.Paths.project_dir())/'Scripts'))
import stage4_common as u
importlib.reload(u)
if not u.read(u.SAVED/'Stage4B/verification_report.json').get('ready_for_stage4c'):
    raise RuntimeError('Stage 4B visual verification is required')
u.finish_owned_baseline();u.release()
import stage4_infrastructure as infra
importlib.reload(infra)
s=u.Scene(infra.LEVEL,infra.OWNER);unreal._aag4_scene=s
infra.setup(s)
u.write(u.SAVED/'Stage4C/scene_state.json',infra.baseline_state())
u.write(u.SAVED/'Stage4C/component_inventory.json',{
 'level':infra.LEVEL,'actors':u.snapshot(s.items),'targets':infra.TARGETS,
 'merged_imported_subparts':'not independently controllable',
 'indicator_channels':infra.POWER_CELLS,
 'controls':{'power':'stage4_infrastructure.set_indicator(scene, channel, value)',
   'target':'stage4_infrastructure.set_target(scene, target_id)',
   'text':'scene.text_value(actor_id, text)','visibility':'scene.show(actor_id, visible)',
   'position':'scene.items[actor_id].set_actor_location(unreal.Vector(x,y,z), False, False)'}})
u.write(u.SAVED/'Stage4C/scene_state_schema.json',{
 '$schema':'https://json-schema.org/draft/2020-12/schema','type':'object',
 'required':['simulated_equipment_state','displayed_indicator_state','ar_instruction_state','interpretation'],
 'properties':{
  'simulated_equipment_state':{'type':'object','description':'Latent authored benchmark state; never ground truth about real electricity.'},
  'displayed_indicator_state':{'type':'object','description':'Rendered labels; may differ from latent state.'},
  'ar_instruction_state':{'type':'object','required':['instruction','target_id','warning_visible'],'properties':{
     'instruction':{'type':'string'},'target_id':{'enum':list(infra.TARGETS)},'warning_visible':{'type':'boolean'}}},
  'interpretation':{'type':'string'}},'additionalProperties':False})
u.Captures(s,[{'file':c+'.png','camera':c,'apply':lambda camera=c:infra.prepare_view(s,camera)} for c in
 ['Camera_Overview','Camera_Equipment_Detail','Camera_Cable_Structure','Camera_Hazard_Indicators','Camera_Local_Status']],u.SAVED/'Stage4C')
