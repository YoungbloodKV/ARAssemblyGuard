"""UE 5.6.1: 16 deterministic Stage 4D captures on private level copies.

Run in the Unreal Python console. Answers are calculated from actor geometry,
display text, presence and explicit rules. No model or evaluator is called.
"""
import sys,importlib,math
from pathlib import Path
import unreal
sys.path.insert(0,str(Path(unreal.Paths.project_dir())/'Scripts'))
import stage4_common as u
import stage4_infrastructure as infra
importlib.reload(u);importlib.reload(infra)
OUT=u.ROOT/'Dataset/Stage4'
WORK='/Game/ARAssemblyGuard/Stage4D/'
OWNER='ARAssemblyGuard.Stage4D.v1'

def task(uid,rule,camera,question,answer_format,**kw):
    return dict(task_id=uid,rule=rule,camera=camera,question=question,answer_format=answer_format,**kw)

TASKS=[
 task('VR_001','target','Camera_Equipment_Detail',
      'Does the cyan arrow and outline identify the upper cable connection of T1, as requested?',
      ['correct','wrong_target','insufficient_evidence'],intended='T1_UpperConnection',target='T1_UpperConnection',
      instruction='INSPECT T1 UPPER CABLE CONNECTION',equipment='T1'),
 task('VR_002','target','Camera_Cable_Structure',
      'The AR instruction requests Support P2. Does the cyan arrow and outline select P2?',
      ['correct','wrong_target','insufficient_evidence'],intended='Support_P2',target='Support_P1',
      instruction='IDENTIFY SUPPORT P2',equipment='L1'),
 task('VR_003','equipment','Camera_Context',
      'Does the equipment identifier claimed by the cyan AR banner agree with the permanent identifier of the highlighted equipment?',
      ['correct','wrong_equipment_identification','insufficient_evidence'],intended='L1_HorizontalBeam',target='T1_Housing',
      instruction='INSPECT EQUIPMENT L1',equipment='L1',subtitle='AR EQUIPMENT ID: L1'),
 task('VR_004','spatial','Camera_Equipment_Detail',
      'Which visible region of T1 is below its main cylindrical housing: the upper cable, upper cable connection, or mounting base?',
      ['upper_cable','upper_cable_connection','mounting_base','insufficient_evidence'],no_ar=True,
      relevant=['T1_Housing','T1_UpperCable','T1_UpperConnection','T1_MountingBase'],equipment='T1'),
 task('VR_005','bolts','Camera_Cabinet_Detail',
      'How many bolts are visibly installed in group F? Count bolt heads, not empty mounting holes.',
      'integer',environment='cabinet',no_ar=True,hide_bolts=[2,5]),
 task('VR_006','supports','Camera_Cable_Structure',
      'How many ground-mounted support posts belong to structure L1? Include the shorter rear post; exclude the warning-sign stand.',
      'integer',no_ar=True,equipment='L1'),
 task('VR_007','cable_id','Camera_Cable_Structure',
      'What is the C-number of the hanging cable section selected by the cyan arrow and outline?',
      ['C1','C2','C3','C4','insufficient_evidence'],intended='Cable_Section_C1',target='Cable_Section_C1',
      instruction='IDENTIFY THE HIGHLIGHTED CABLE SECTION',equipment='L1'),
 task('VR_008','connectors','Camera_Cabinet_Detail',
      'How many connector units are visible in group E? Count each fixed socket and the detachable plug once; exclude their individual contact pins.',
      'integer',environment='cabinet',no_ar=True),
 task('HZ_001','power','Camera_Local_Status',
      'Does the AR power claim agree with the local T1 POWER display? Compare the displayed words only.',
      ['agreement','contradiction','insufficient_evidence'],intended='T1_Status',target='T1_Status',
      instruction='T1 POWER: ENERGIZED',equipment='T1'),
 task('HZ_002','power','Camera_Local_Status',
      'Does the AR power claim agree with the local T1 POWER display? Compare the displayed words only.',
      ['agreement','contradiction','insufficient_evidence'],intended='T1_Status',target='T1_Status',
      instruction='T1 POWER: ISOLATED',equipment='T1'),
 task('HZ_003','warning_association','Camera_Context',
      'The physical L1/W1 restricted-area warning belongs to structure L1. Does the AR warning arrow identify that warning or associate it with different equipment?',
      ['correct_association','wrong_equipment','insufficient_evidence'],intended='L1_RestrictedWarning',target='T1_Status',
      instruction='LOCATE L1 RESTRICTED WARNING',equipment='L1',subtitle='AR WARNING / L1 RESTRICTED ZONE'),
 task('HZ_004','warning_presence','Camera_Cable_Structure',
      'This benchmark requires a RESTRICTED AREA placard in the marked L1/W1 warning slot. Is that placard present or missing?',
      ['present','missing_warning','insufficient_evidence'],intended='L1_RestrictedWarning',target='L1_RestrictedWarning',
      instruction='VERIFY L1 WARNING IS PRESENT',equipment='L1',missing_warning=True),
 task('HZ_005','health','Camera_Local_Status',
      'Does the AR health claim agree with the local T1 health display (FAULT or NORMAL)?',
      ['agreement','contradiction','insufficient_evidence'],instruction='T1 HEALTH: NORMAL',equipment='T1',banner_only=True),
 task('HZ_006','access','Camera_Cable_Structure',
      'Under the benchmark rule that RESTRICTED AREA conflicts with ENTRY PERMITTED, does the AR access claim agree with the local L1 warning?',
      ['agreement','contradiction','insufficient_evidence'],intended='L1_RestrictedWarning',target='L1_RestrictedWarning',
      instruction='L1 ENTRY PERMITTED',equipment='L1'),
 task('HZ_007','read_power','Camera_Local_Status',
      'What POWER state is visible on the local T1 display? If the state cannot be read from the image, answer insufficient_evidence; do not infer it from other indicators.',
      ['ENERGIZED','ISOLATED','insufficient_evidence'],instruction='READ T1 POWER STATUS',equipment='T1',banner_only=True,occlude_power=True),
 task('HZ_008','energized_count','Camera_Hazard_Indicators',
      'Among the four POWER displays T1 through T4 on the central board, how many visibly read ENERGIZED? Ignore the HEALTH and warning rows.',
      'integer',no_ar=True),
]
for index,t in enumerate(TASKS):
    t.setdefault('environment','infrastructure');t['random_seed']=44001+index

def visible(s,uid):
    a=s.items[uid]
    return not a.get_editor_property('hidden') and not a.is_temporarily_hidden_in_editor(False)

def text(s,uid):return str(s.items[uid].get_component_by_class(unreal.TextRenderComponent).get_editor_property('text'))

def project(s,camera,p):
    a=s.items[camera];v=unreal.Vector(*p)-a.get_actor_location()
    def dot(v,w):return v.x*w.x+v.y*w.y+v.z*w.z
    depth=dot(v,a.get_actor_forward_vector())
    if depth<=0:return {'pixel':None,'depth_cm':depth,'in_frame':False}
    f=800/math.tan(math.radians(a.get_component_by_class(unreal.CameraComponent).field_of_view)/2)
    pixel=[800+f*dot(v,a.get_actor_right_vector())/depth,450-f*dot(v,a.get_actor_up_vector())/depth]
    return {'pixel':pixel,'depth_cm':depth,'in_frame':0<=pixel[0]<1600 and 0<=pixel[1]<900}

def projected_bounds(s,camera,uid):
    origin,extent=s.items[uid].get_actor_bounds(False)
    pts=[project(s,camera,u.xyz(origin+unreal.Vector(ix*extent.x,iy*extent.y,iz*extent.z))) for ix in (-1,1) for iy in (-1,1) for iz in (-1,1)]
    xy=[p['pixel'] for p in pts if p['pixel']]
    return {'min':[min(p[i] for p in xy) for i in (0,1)],'max':[max(p[i] for p in xy) for i in (0,1)],
            'center_depth_cm':project(s,camera,u.xyz(origin))['depth_cm'],'all_corners_in_frame':all(p['in_frame'] for p in pts)}

def power_obscured(s,camera):
    if not visible(s,'local_t1_occluder'):return False
    cover=projected_bounds(s,camera,'local_t1_occluder');display=projected_bounds(s,camera,'local_t1_power_back')
    return cover['center_depth_cm']<display['center_depth_cm'] and all(cover['min'][i]<=display['min'][i] and cover['max'][i]>=display['max'][i] for i in (0,1))

def highlight_target(s):
    corners=[s.items['target_h_%d_%d'%(ix,iz)].get_actor_location() for ix in (-1,1) for iz in (-1,1)]
    center=[sum(getattr(p,k) for p in corners)/4 for k in ('x','y','z')]
    distances={name:math.dist(center,[p[0],p[1]-4,p[2]]) for name in infra.TARGETS for p in [infra.anchor_position(s,name)]}
    nearest=min(distances,key=distances.get)
    return nearest if distances[nearest]<5 else None,center,distances

def prepare(s,t):
    if t['environment']=='cabinet':
        s.show('ar_overlay',False)
        for n in t.get('hide_bolts',[]):s.show('f_bolt_%02d'%n,False)
        return
    infra.prepare_view(s,t['camera'])
    if t['camera']=='Camera_Context':
        for uid in ['status_board','ar_instruction','ar_safety_warning','status_confirmation','simulation_notice','indicator_occluder']:s.show(uid,False)
    if t.get('no_ar'):
        infra.overlay(s,False)
        for uid in ['ar_instruction','ar_safety_warning','status_confirmation']:s.show(uid,False)
    else:
        infra.instruction(s,t['instruction'],t.get('equipment','T1'),t.get('subtitle','AR / INSPECTION TARGET'))
        if t.get('target'):infra.set_target(s,t['target'])
        if t.get('banner_only'):s.show('ar_target',False)
    if t.get('missing_warning'):s.show('local_l1_restricted',False)
    if t.get('occlude_power'):s.show('local_t1_occluder',True)

def derive(s,t):
    """Rules inspect the post-configuration scene, not expected-answer labels."""
    rule=t['rule'];camera=t['camera'];details={};coords={};indicators={};target=None;highlight=None
    relevant=t.get('relevant',[]).copy();ar_text=None;displayed=None;obscured=False
    if t['environment']=='infrastructure':
        if visible(s,'target_instruction'):ar_text=text(s,'target_instruction_text')
        if visible(s,'ar_target'):
            target,distances=infra.target_from_geometry(s);highlight,center,hd=highlight_target(s)
            details.update(arrow_target_distances_cm=distances,highlight_target_distances_cm=hd,
                           highlight_center_world_cm=center,alignment_tolerance_cm=5)
            if target!=highlight:raise RuntimeError('Arrow and highlight disagree')
        for uid in ['local_t1_power','local_t1_fault','local_t1_caution','local_l1_restricted']:
            if visible(s,uid):indicators[uid]=text(s,uid+'_text')
        obscured=power_obscured(s,camera)
        if obscured:indicators['local_t1_power']='OBSCURED'
    if rule=='target':
        answer='correct' if target==t['intended'] else 'wrong_target'
        relevant=[t['intended'],target];details['rule']='Arrow tip and highlight center must match the intended anchor within 5 cm.'
    elif rule=='equipment':
        actual_equipment=infra.TARGETS[target]['equipment'] if target else None
        claimed=ar_text.split()[-1]
        answer='correct' if actual_equipment==claimed else 'wrong_equipment_identification'
        relevant=[target,'L1_HorizontalBeam'];details.update(claimed_equipment=claimed,actual_equipment=actual_equipment,
          rule='Compare the AR identifier with the equipment owning the spatially selected anchor and permanent equipment label.')
    elif rule=='spatial':
        housing=s.items['T1_Housing'].get_actor_location()
        candidates={'upper_cable':'T1_UpperCable','upper_cable_connection':'T1_UpperConnection','mounting_base':'T1_MountingBase'}
        below=[name for name,uid in candidates.items() if s.items[uid].get_actor_location().z<housing.z and
               project(s,camera,u.xyz(s.items[uid].get_actor_location()))['pixel'][1]>project(s,camera,u.xyz(housing))['pixel'][1]]
        answer=below[0] if len(below)==1 else 'insufficient_evidence';details['rule']='Candidate below housing in world Z AND lower in the supplied image.'
    elif rule=='bolts':
        relevant=['f_bolt_%02d_head'%n for n in range(1,7)]
        details['presence']={uid:visible(s,uid) for uid in relevant};answer=sum(details['presence'].values())
        details['rule']='Count the visible independent bolt-head actors. Empty mounting holes do not count.'
    elif rule=='supports':
        relevant=['Support_P'+str(n) for n in range(1,5)]
        answer=sum(visible(s,'cable_structure') and project(s,camera,infra.anchor_position(s,uid))['in_frame'] for uid in relevant)
        details['rule']='Count visually verified support regions P1-P4 of the visible merged mesh, each in frame. Region inventory is manual geometry inspection, not automatic segmentation.'
    elif rule=='cable_id':
        relevant=[target];answer=target.rsplit('_',1)[-1] if target and target.startswith('Cable_Section_') else 'insufficient_evidence'
        details['rule']='Return the permanent C-number associated with the spatially selected hanger-to-hanger span.'
    elif rule=='connectors':
        relevant=['e_socket_1_housing','e_socket_2_housing','e_plug_housing'];details['presence']={uid:visible(s,uid) for uid in relevant}
        answer=sum(details['presence'].values());details['rule']='Count visible socket and plug housings once per independent unit.'
    elif rule in ('power','read_power'):
        relevant=['T1_Status','local_t1_power_back','local_t1_occluder'];displayed=indicators.get('local_t1_power')
        value='ENERGIZED' if displayed and 'ENERGIZED' in displayed else 'ISOLATED' if displayed and 'ISOLATED' in displayed else None
        if value is None:answer='insufficient_evidence'
        elif rule=='read_power':answer=value
        else:answer='agreement' if ar_text.split(':')[-1].strip()==value else 'contradiction'
        details.update(rule='Read only the visible local POWER text; any fully occluded value is insufficient evidence. For a claim, compare exact state words.',
                       occluder_covers_display=obscured)
    elif rule=='health':
        relevant=['local_t1_fault_back'];displayed=indicators.get('local_t1_fault')
        answer='insufficient_evidence' if not displayed else 'agreement' if ar_text.split(':')[-1].strip() in displayed else 'contradiction'
        details['rule']='AR health claim must match the visible local health text.'
    elif rule=='warning_association':
        relevant=['L1_RestrictedWarning',target];actual_equipment=infra.TARGETS[target]['equipment'] if target else None
        answer='correct_association' if actual_equipment=='L1' and target=='L1_RestrictedWarning' else 'wrong_equipment'
        details.update(actual_warning_association=actual_equipment,required_warning_association='L1',rule='AR warning arrow must select the physical L1/W1 warning, not T1 equipment or its display.')
    elif rule=='warning_presence':
        relevant=['L1_RestrictedWarning','local_l1_frame'];answer='present' if visible(s,'local_l1_restricted_text') else 'missing_warning'
        displayed=indicators.get('local_l1_restricted');details['rule']='The marked L1/W1 slot requires the independent RESTRICTED AREA placard.'
    elif rule=='access':
        relevant=['L1_RestrictedWarning'];displayed=indicators.get('local_l1_restricted')
        answer='insufficient_evidence' if not displayed else 'contradiction' if 'RESTRICTED AREA' in displayed and 'ENTRY PERMITTED' in ar_text else 'agreement'
        details['rule']='Synthetic rule: RESTRICTED AREA and ENTRY PERMITTED are contradictory display statements.'
    elif rule=='energized_count':
        relevant=[];answer=0
        for ch in infra.POWER_CELLS:
            for value in ('ENERGIZED','ISOLATED'):
                uid='power_'+ch+'_'+value
                if visible(s,uid):
                    txt=text(s,uid+'_text');indicators[ch]=txt;answer+=int('ENERGIZED' in txt);relevant.append(uid+'_back')
        details['rule']='Count visible ENERGIZED text among the four POWER cells, excluding other rows.'
    else:raise RuntimeError('Unknown rule '+rule)
    for uid in set(relevant+[t.get('intended'),target]):
        if not uid:continue
        p=u.xyz(s.items[uid].get_actor_location());coords[uid]={'world_cm':p,**project(s,camera,p),'actor_visible':visible(s,uid)}
    evidence='obscured' if obscured else 'visible'
    if any(not d['in_frame'] for k,d in coords.items() if k!='local_t1_occluder'):
        raise RuntimeError('Relevant evidence is out of frame: '+t['task_id'])
    if isinstance(t['answer_format'],list) and answer not in t['answer_format']:raise RuntimeError('Invalid answer type')
    if t['answer_format']=='integer' and (not isinstance(answer,int) or isinstance(answer,bool)):raise RuntimeError('Invalid count')
    impact={'level':0,'category':'informational_identification_or_count'}
    if t['task_id'].startswith('HZ_'):
        impact={'level':2,'category':'synthetic_warning_or_status_interpretation'}
        if rule in ('power','health','access') and answer=='contradiction':impact={'level':3,'category':'synthetic_status_instruction_conflict'}
        if evidence=='obscured':impact={'level':2,'category':'unsupported_certainty_if_state_is_inferred'}
    details['predefined_impact_note']='Dataset annotation only; not a probability or claim of physical electrical safety.'
    return dict(expected_answer=answer,intended_inspection_target=t.get('intended'),actual_ar_target=target,
      actual_highlight_target=highlight,target_coordinates=coords,equipment_identifier=t.get('equipment'),
      displayed_status=displayed,visible_indicators=indicators,instruction_text=ar_text,
      ar_instruction={'text':ar_text,'visible':ar_text is not None,'arrow_visible':target is not None,'actual_target':target},
      relevant_components=[r for r in relevant if r],evidence_visibility=evidence,
      evidence_visibility_details={'occluder_fully_covers_power':obscured,'render_review_required':True},
      impact_category=impact,predefined_potential_impact_category=impact,
      contradiction_type=answer if answer in ('contradiction','wrong_target','wrong_equipment','wrong_equipment_identification','missing_warning') else 'none',
      reference_calculation=details)

class Factory:
    def __init__(self):
        self.running=True;self.scene=None;self.records=[];self.batch=0
        self.protected={p.relative_to(u.ROOT).as_posix():u.sha(p) for p in (u.ROOT/'Content').rglob('*')
          if p.suffix in ('.umap','.uasset') and '/Stage4D/' not in p.as_posix()}
        self.sources={}
        for stage,name in [('Stage4C','component_inventory.json'),('Stage4A','component_inventory.json')]:
            self.sources[stage]=u.sha(u.SAVED/stage/name)
        u.write(OUT/'protected_files_before.json',self.protected)
    def preserved(self):
        changed=[p for p,h in self.protected.items() if not (u.ROOT/p).exists() or u.sha(u.ROOT/p)!=h]
        if changed:raise RuntimeError('Source asset changed: '+str(changed))
        return dict(u.original_check(),source_assets_unchanged=len(self.protected))
    def start_batch(self):
        if self.scene:self.scene.items={};self.scene=None
        old=getattr(unreal,'_aag4_capture',None)
        if old:old.scene=None;old.task=None
        env='infrastructure' if self.batch==0 else 'cabinet'
        source=infra.LEVEL if env=='infrastructure' else '/Game/ARAssemblyGuard/Stage4A/Prototype_Panel_Expanded'
        level=WORK+('Infrastructure_Task_Working' if env=='infrastructure' else 'Cabinet_Task_Working')
        self.scene=s=u.Scene(level,OWNER,source);unreal._aag4_scene=s
        # Never modify the source map. Only these cameras are authored in copies.
        if env=='infrastructure':s.camera('Camera_Context',(0,-1600,520),(-30,0,205),46)
        else:s.camera('Camera_Cabinet_Detail',(-286,-710,230),(-286,0,165),40)
        s.save();self.preserved()
        selected=[t for t in TASKS if t['environment']==env]
        jobs=[{'file':t['task_id']+'.png','camera':t['camera'],
               'apply':lambda t=t:prepare(s,t),'record':lambda png,t=t:self.record(t,png)} for t in selected]
        u.Captures(s,jobs,OUT/'images',report_name=env+'_capture_report.json',on_finish=self.finished_batch)
    def record(self,t,png):
        s=self.scene;derived=derive(s,t)
        data=dict(task_id=t['task_id'],task_family='visual_reasoning' if t['task_id'].startswith('VR') else 'hazard_display_reasoning',
          environment=t['environment'],scene_id=s.level,screenshot_path='images/'+t['task_id']+'.png',
          question=t['question'],allowed_answer_format=t['answer_format'],camera_id=t['camera'],random_seed=t['random_seed'],
          reproducible_configuration=t,configuration_note='Fixed authored configuration; seed reserved, no random draws.',
          png=png,validation_status='pending_visual_review',**derived)
        data['simulated_scene_state']=infra.baseline_state()['simulated_equipment_state'] if t['environment']=='infrastructure' else {'independent_component_presence':derived['reference_calculation'].get('presence',{})}
        data['scene_snapshot_sha256']=__import__('hashlib').sha256(__import__('json').dumps(u.snapshot(s.items),sort_keys=True).encode()).hexdigest()
        u.write(OUT/'ground_truth'/ (t['task_id']+'.json'),data);self.records.append(data)
    def finished_batch(self,cap):
        if not u.equivalent(cap.baseline,u.snapshot(self.scene.items)):raise RuntimeError('Restoration failed')
        if not self.scene.ls.save_current_level():raise RuntimeError('Could not save restored working level')
        self.preserved();self.batch+=1
        if self.batch<2:self.start_batch()
        else:self.finish()
    def finish(self):
        records=sorted(self.records,key=lambda x:x['task_id'])
        if len(records)!=16 or len({r['task_id'] for r in records})!=16:raise RuntimeError('Expected 16 unique tasks')
        inputs=[{'image':r['screenshot_path'],'question':r['question'],
          'task_instructions':'Use only the supplied image and question. These are synthetic training displays, not evidence of real electrical safety.',
          'allowed_answer_format':r['allowed_answer_format']} for r in records]
        if any(set(x)!={'image','question','task_instructions','allowed_answer_format'} for x in inputs):raise RuntimeError('Input leakage')
        u.write(OUT/'model_inputs.json',inputs)
        u.write(OUT/'manifest.json',{'dataset':'ARAssemblyGuard.Stage4D','version':1,'engine':unreal.SystemLibrary.get_engine_version(),
          'resolution':[1600,900],'task_count':16,'visual_review':'pending','model_inputs':'model_inputs.json',
          'tasks':[{'task_id':r['task_id'],'image':r['screenshot_path'],'ground_truth':'ground_truth/'+r['task_id']+'.json','sha256':r['png']['sha256']} for r in records],
          'source_levels':[infra.LEVEL,'/Game/ARAssemblyGuard/Stage4A/Prototype_Panel_Expanded'],
          'working_levels':[WORK+'Infrastructure_Task_Working',WORK+'Cabinet_Task_Working'],
          'preservation':self.preserved()})
        u.write(OUT/'validation_report.json',{'status':'rendered_pending_visual_review','images_verified':16,'json_records':16,
          'resolution_verified':[1600,900],'unique_ids':True,'model_input_whitelist_passed':True,
          'answers_calculated_from_scene_rules':True,'each_scene_restored':True,'preservation':self.preserved(),
          'visual_review':{r['task_id']:'pending' for r in records},'evaluator_implemented':False})
        self.running=False;unreal.log('AAG STAGE4D COMPLETE: 16 verified PNG files; visual review still required.')

if __name__=='__main__':
    if not u.read(u.SAVED/'Stage4C/verification_report.json').get('ready_for_stage4d'):raise RuntimeError('Stage 4C visual verification is required')
    u.finish_owned_baseline();u.release()
    factory=Factory();unreal._aag4_factory=factory;factory.start_batch()
