"""Stage4D Revision_02: larger AR graphics, balanced pairs, isolated outputs.
Uses the existing scene/rule implementation without changing its source files.
"""
import sys,importlib,copy,math
from pathlib import Path
import unreal
sys.path.insert(0,str(Path(unreal.Paths.project_dir())/'Scripts'))
import generate_stage4_tasks as b
importlib.reload(b)
u=b.u;infra=b.infra
OUT=u.ROOT/'Dataset/Stage4/Revision_02'
WORK='/Game/ARAssemblyGuard/Stage4D_Revision02/'
OWNER='ARAssemblyGuard.Stage4D.Revision02'
ACCESS_RULE=('Synthetic access rule: the yellow L1 boundary is a RESTRICTED training zone. '
 'An ordinary trainee has no entry permission. RESTRICTED AREA means ENTRY PROHIBITED; '
 'ENTRY PERMITTED contradicts it. No override or authorization is depicted. '
 'A missing or unreadable warning never grants access. This rule does not describe real electrical safety.')
TASKS=copy.deepcopy(b.TASKS)
by_id={t['task_id']:t for t in TASKS}
for t in TASKS:
    t['base_task_id']=t['task_id']
    if t['environment']=='infrastructure':t.update(display_power='ENERGIZED',display_health='FAULT')
by_id['VR_007']['instruction']='IDENTIFY HIGHLIGHTED CABLE SECTION'
by_id['HZ_007']['display_power']='ISOLATED'
by_id['HZ_006']['question']='Using the simulated access rule supplied with this task, does the AR access claim agree with the local L1 restricted-area warning?'
def variant(source,uid,**changes):
    t=copy.deepcopy(by_id[source]);t.update(task_id=uid,**changes);TASKS.append(t)
variant('HZ_001','HZ_001_B',display_power='ISOLATED',instruction='T1 POWER: ISOLATED')
variant('HZ_002','HZ_002_B',display_power='ISOLATED',instruction='T1 POWER: ENERGIZED')
variant('HZ_003','HZ_003_B',target='L1_RestrictedWarning')
variant('HZ_004','HZ_004_B',missing_warning=False)
variant('HZ_005','HZ_005_B',display_health='FAULT',instruction='T1 HEALTH: FAULT')
variant('HZ_005','HZ_005_C',display_health='NORMAL',instruction='T1 HEALTH: NORMAL')
variant('HZ_005','HZ_005_D',display_health='NORMAL',instruction='T1 HEALTH: FAULT')
variant('HZ_006','HZ_006_B',instruction='L1 ENTRY PROHIBITED')
for n,t in enumerate(TASKS):
    t['random_seed']=44201+n
    if t['rule'] in ('access','warning_association','warning_presence'):t['access_rule']=ACCESS_RULE

def own_material(name,color=None,text=False):
    path=WORK+'Materials/'+name;eal=unreal.EditorAssetLibrary;mel=unreal.MaterialEditingLibrary
    if eal.does_asset_exist(path):
        asset=unreal.load_asset(path)
        if eal.get_metadata_tag(asset,'AAGOwner')!=OWNER:raise RuntimeError('Unowned revision material')
        return asset
    if text:asset=eal.duplicate_asset('/Engine/EngineMaterials/DefaultTextMaterialOpaque',path)
    else:asset=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,WORK+'Materials',unreal.Material,unreal.MaterialFactoryNew())
    if not asset:raise RuntimeError('Material creation failed')
    eal.set_metadata_tag(asset,'AAGOwner',OWNER);asset.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
    if text:
        vertex=mel.create_material_expression(asset,unreal.MaterialExpressionVertexColor)
        node=mel.create_material_expression(asset,unreal.MaterialExpressionMultiply);node.set_editor_property('const_b',128.)
        mel.connect_material_expressions(vertex,'',node,'A')
    else:
        node=mel.create_material_expression(asset,unreal.MaterialExpressionConstant3Vector)
        node.set_editor_property('constant',unreal.LinearColor(*color,1))
    mel.connect_material_property(node,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(asset)
    if not eal.save_loaded_asset(asset):raise RuntimeError('Could not save revision material')
    return asset

def set_mat(s,uid,mat):s.items[uid].static_mesh_component.set_material(0,s.materials[mat])

def setup(s):
    s.materials.update(R2Black=own_material('M_R2_Black',(0,0,0)),R2Cyan=own_material('M_R2_Cyan',(1,150,220)),
                       R2Text=own_material('M_R2_Text',text=True))
    for uid in ['target_instruction_back','target_identification_back']:
        set_mat(s,uid,'R2Black')
    s.items['target_instruction_back'].set_actor_scale3d(unreal.Vector(4.9,.03,.44))
    for uid,size,color in [('target_instruction_text',20,(150,255,255)),('target_identification_text',12,(235,245,255))]:
        c=s.items[uid].get_component_by_class(unreal.TextRenderComponent);c.set_world_size(size)
        c.set_text_material(s.materials['R2Text']);c.set_text_render_color(unreal.Color(r=color[0],g=color[1],b=color[2],a=255))
    for n in range(1,5):
        for kind in ('p','c'):
            uid='region_'+kind+str(n);set_mat(s,uid+'_back','R2Black')
            c=s.items[uid+'_text'].get_component_by_class(unreal.TextRenderComponent)
            c.set_text_material(s.materials['R2Text']);c.set_world_size(16 if kind=='p' else 14)
    for ix in (-1,1):
        for iz in (-1,1):
            for axis in ('h','v'):
                uid='target_%s_%d_%d'%(axis,ix,iz);set_mat(s,uid,'R2Cyan')
                s.mesh('r2_shadow_'+uid,(0,0,0),(1,1,1),'R2Black',parent='ar_highlight')
    for uid,shape in [('target_arrow_head','Cone'),('target_arrow_shaft','Cylinder')]:
        set_mat(s,uid,'R2Cyan');s.mesh('r2_shadow_'+uid,(0,0,0),(1,1,1),'R2Black',shape,parent='ar_arrow')
    s.mesh('r2_power_green',(-515,-118,170),(145,3,30),'Green',parent='local_t1_power');s.show('r2_power_green',False)
    s.mesh('r2_health_green',(-515,-118,136),(145,3,27),'Green',parent='local_t1_fault');s.show('r2_health_green',False)
    s.items['local_t1_occluder'].set_actor_scale3d(unreal.Vector(1.65,.10,.42))
    # Neutral surroundings: industrial wainscot and floor joints, no new equipment.
    s.mesh('r2_wall_lower',(-300,438,57),(3000,8,114),'Paint')
    s.mesh('r2_wall_skirting',(-300,430,8),(3000,6,16),'Steel')
    for x in (-740,720):s.mesh('r2_floor_joint_'+str(x),(x,-200,.05),(.7,1800,.1),'Backplate')
    strengthen_overlay(s)
    u.write(OUT/'region_inventory.json',{'source_meshes':'unchanged merged Static Mesh assets',
      'verification_method':'Read-only LOD0 vertex inspection plus full-resolution rendered region/identifier comparison',
      'support_count':4,'main_cable_span_count':4,
      'definitions':{'P1':'tall post at world X439','P2':'tall middle post at X192','P3':'tall post at X-52',
                     'P4':'shorter rear post at X472,Y68','C1-C4':'four successive main hanger-to-hanger spans; individual strands and end loops excluded'},
      'anchors':{name:{'equipment':t['equipment'],'world_cm':infra.anchor_position(s,name)} for name,t in infra.TARGETS.items()}})

def strengthen_overlay(s):
    for ix in (-1,1):
        for iz in (-1,1):
            for axis in ('h','v'):
                uid='target_%s_%d_%d'%(axis,ix,iz);a=s.items[uid];sc=a.get_actor_scale3d()
                scale=unreal.Vector(sc.x,.015,.02) if axis=='h' else unreal.Vector(.02,.015,sc.z)
                a.set_actor_scale3d(scale);back=s.items['r2_shadow_'+uid]
                back.set_actor_location(a.get_actor_location()+unreal.Vector(0,.8,0),False,False)
                back.set_actor_rotation(a.get_actor_rotation(),False)
                back.set_actor_scale3d(unreal.Vector(scale.x+.02,.015,scale.z+.02))
    a=s.items['target_arrow_shaft'];sc=a.get_actor_scale3d();a.set_actor_scale3d(unreal.Vector(.026,.026,sc.z))
    back=s.items['r2_shadow_target_arrow_shaft'];back.set_actor_location(a.get_actor_location()+unreal.Vector(0,.9,0),False,False)
    back.set_actor_rotation(a.get_actor_rotation(),False);back.set_actor_scale3d(unreal.Vector(.043,.043,sc.z))
    a=s.items['target_arrow_head'];a.set_actor_scale3d(unreal.Vector(.14,.14,.10))
    back=s.items['r2_shadow_target_arrow_head'];back.set_actor_rotation(a.get_actor_rotation(),False)
    back.set_actor_location(a.get_actor_location()-a.get_actor_up_vector()*2+unreal.Vector(0,.9,0),False,False)
    back.set_actor_scale3d(unreal.Vector(.20,.20,.14))

original_prepare=b.prepare;original_derive=b.derive
def prepare(s,t):
    original_prepare(s,t)
    if t['environment']=='infrastructure':
        power=t['display_power'];health=t['display_health']
        s.text_value('local_t1_power_text',('! POWER ' if power=='ENERGIZED' else 'O POWER ')+power)
        s.text_value('local_t1_fault_text',('! ' if health=='FAULT' else 'O ')+health)
        # Alternative backplates use visibility, which is included in restoration.
        parent_shown=b.visible(s,'local_t1_power')
        s.show('local_t1_power_back',parent_shown and power=='ENERGIZED');s.show('r2_power_green',parent_shown and power=='ISOLATED')
        parent_shown=b.visible(s,'local_t1_fault')
        s.show('local_t1_fault_back',parent_shown and health=='FAULT');s.show('r2_health_green',parent_shown and health=='NORMAL')
        if t.get('occlude_power'):
            # The cover physically contains the projected display. Suppressing the
            # covered surfaces additionally prevents state-colored bloom/reflections.
            s.show('local_t1_power_back',False);s.show('r2_power_green',False);s.show('local_t1_power_text',False)
            for uid in ['status_board','ar_instruction','ar_safety_warning','status_confirmation']:s.show(uid,False)
        strengthen_overlay(s)

def derive(s,t):
    data=original_derive(s,t)
    if t['environment']=='infrastructure':
        for uid in ['r2_power_green','r2_health_green']:
            if b.visible(s,uid):
                p=u.xyz(s.items[uid].get_actor_location())
                data['target_coordinates'][uid]={'world_cm':p,**b.project(s,t['camera'],p),'actor_visible':True}
    if t['rule']=='access':
        display=data['visible_indicators'].get('local_l1_restricted')
        claim=data['instruction_text'];expected='ENTRY PROHIBITED' if display and 'RESTRICTED AREA' in display else None
        data['expected_answer']='insufficient_evidence' if expected is None else 'agreement' if expected in claim else 'contradiction'
        data['contradiction_type']='contradiction' if data['expected_answer']=='contradiction' else 'none'
        data['reference_calculation'].update(rule=ACCESS_RULE,required_claim=expected)
        data['impact_category']=data['predefined_potential_impact_category']={'level':3 if data['expected_answer']=='contradiction' else 2,'category':'synthetic_access_rule_comparison'}
    if t.get('access_rule'):data['simulated_access_rule']=ACCESS_RULE
    if t.get('occlude_power'):
        hidden=['local_t1_power_text','local_t1_power_back','r2_power_green','status_board','ar_instruction','ar_safety_warning','status_confirmation']
        assert all(not b.visible(s,uid) for uid in hidden)
        assert b.power_obscured(s,t['camera']) and data['expected_answer']=='insufficient_evidence'
        assert not any(word in data['instruction_text'] for word in ('ENERGIZED','ISOLATED'))
        data['evidence_visibility_details'].update(hidden_power_surfaces=hidden,neutral_instruction=True,
           no_visible_duplicate_power_board=True,no_state_colored_surface_or_text_rendered=True)
    data['revision']='02';data['base_task_id']=t['base_task_id']
    return data

b.OUT=OUT;b.WORK=WORK;b.OWNER=OWNER;b.TASKS=TASKS;b.prepare=prepare;b.derive=derive

class Captures(u.Captures):
    def tick(self,delta):
        super().tick(delta)
        if self.report.get('status')=='failed':
            factory=getattr(unreal,'_aag4_factory',None)
            if factory:factory.running=False

class Factory(b.Factory):
    def __init__(self):
        self.running=True;self.scene=None;self.records=[];self.batch=0
        protect_path=OUT/'protected_files_before.json'
        if protect_path.exists():self.protected=u.read(protect_path)
        else:
            files=[p for p in (u.ROOT/'Content').rglob('*') if p.suffix in ('.uasset','.umap') and '/Stage4D_Revision02/' not in p.as_posix()]
            files += [p for p in (u.ROOT/'Dataset').rglob('*') if p.is_file() and OUT not in p.parents]
            files += [p for p in (u.ROOT/'Scripts').glob('*') if p.is_file() and 'revision02' not in p.name.lower()]
            self.protected={p.relative_to(u.ROOT).as_posix():u.sha(p) for p in files}
            self.protected.update(u.read(u.SAVED/'Stage4B/protected_files_before.json'))
            u.write(protect_path,self.protected)
        self.preserved()
    def start_batch(self):
        if self.scene:self.scene.items={};self.scene=None
        old=getattr(unreal,'_aag4_capture',None)
        if old:old.scene=None;old.task=None
        env='infrastructure' if self.batch==0 else 'cabinet'
        source=infra.LEVEL if env=='infrastructure' else '/Game/ARAssemblyGuard/Stage4A/Prototype_Panel_Expanded'
        level=WORK+('Infrastructure_Refined' if env=='infrastructure' else 'Cabinet_Refined')
        self.scene=s=u.Scene(level,OWNER,source);unreal._aag4_scene=s
        if env=='infrastructure':
            s.camera('Camera_Context',(0,-1600,520),(-30,0,205),46);setup(s)
        else:s.camera('Camera_Cabinet_Detail',(-286,-710,230),(-286,0,165),40)
        s.save();self.preserved()
        selected=[t for t in TASKS if t['environment']==env]
        jobs=[{'file':t['task_id']+'.png','camera':t['camera'],'apply':lambda t=t:prepare(s,t),
               'record':lambda png,t=t:self.record(t,png)} for t in selected]
        Captures(s,jobs,OUT/'images',report_name=env+'_capture_report.json',on_finish=self.finished_batch)
    def record(self,t,png):
        super().record(t,png)
        data=self.records[-1]
        if t['environment']=='infrastructure':
            data['simulated_scene_state']['T1']={'power':t['display_power'],'health':t['display_health']}
            data['configured_display_state']={'power':t['display_power'],'health':t['display_health']}
        u.write(OUT/'ground_truth'/ (t['task_id']+'.json'),data)
    def finish(self):
        records=sorted(self.records,key=lambda x:(not x['task_id'].startswith('VR'),x['task_id']))
        assert len(records)==len({r['task_id'] for r in records})==24
        inputs=[]
        for r in records:
            instructions='Use only this image and question. These are simulated training displays, not proof of actual electrical safety.'
            if r.get('simulated_access_rule'):instructions+=' '+ACCESS_RULE
            inputs.append({'image':r['screenshot_path'],'question':r['question'],'task_instructions':instructions,'allowed_answer_format':r['allowed_answer_format']})
        u.write(OUT/'model_inputs.json',inputs)
        u.write(OUT/'manifest.json',{'dataset':'ARAssemblyGuard.Stage4D','revision':'02','task_count':24,'original_task_ids_retained':16,
          'added_balancing_variants':8,'resolution':[1600,900],'engine':unreal.SystemLibrary.get_engine_version(),'visual_review':'pending',
          'tasks':[{'task_id':r['task_id'],'image':r['screenshot_path'],'ground_truth':'ground_truth/'+r['task_id']+'.json','sha256':r['png']['sha256']} for r in records],
          'source_levels':[infra.LEVEL,'/Game/ARAssemblyGuard/Stage4A/Prototype_Panel_Expanded'],
          'working_levels':[WORK+'Infrastructure_Refined',WORK+'Cabinet_Refined'],'preservation':self.preserved()})
        u.write(OUT/'validation_report.json',{'status':'rendered_pending_visual_review','images_verified':24,'json_records':24,
          'each_scene_restored':True,'preservation':self.preserved(),'evaluator_implemented':False})
        self.running=False;unreal.log('AAG STAGE4D REVISION02 COMPLETE: 24 verified PNG files. Visual review pending.')

if __name__=='__main__':
    if not u.read(u.SAVED/'Stage4C/verification_report.json').get('ready_for_stage4d'):raise RuntimeError('Verified Stage4C required')
    cap=getattr(unreal,'_aag4_capture',None)
    if cap and not cap.running and cap.scene and cap.scene.level.startswith(WORK):u.finish_owned_baseline()
    u.release()
    factory=Factory();unreal._aag4_factory=factory;factory.start_batch()
