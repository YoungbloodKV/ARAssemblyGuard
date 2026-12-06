"""Publish only explicitly reviewed evidence; never rewrite earlier revisions."""
import copy,json,shutil,collections
from pathlib import Path
import ar4_spec as s,ar4_plan as p,ar4_review as r
from stage7_factory import digest

NOTES={
'matched_AR_geometry':'Proofs reviewed at 1600x900: no AR, registered cyan mesh, displaced enlarged inverted mesh. Physical module and asymmetric lamp/ports remain identifiable.',
'world_anchored_multiview':'Actual oblique view preserves cyan case/ports at A07; compared with registered frontal proof.',
'tracking_drift':'Oblique drift moves cyan housing across the A07/A08 boundary while physical labels and ports stay fixed.',
'ghost_missing_hardware':'Empty slot and dangling plugs remain visible; added translucent case has no opaque physical body.',
'physical_move_stale_AR':'Opaque A07 and its label shift left in screen coordinates; cyan mesh stays at its former slot.',
'exploded_reference':'Cyan fasteners and face separate in depth; opaque A07 remains assembled. Oblique view makes separation visible.',
'incorrect_virtual_depth':'Cyan housing is displaced from the front face and renders across opaque cabinet geometry. Question asks registration consistency, not inference of renderer settings.',
'competing_components':'Cyan A07 lamp/ports match; amber A08 reference is inverted, with corner features in opposite positions.',
'partial_connector_vs_ghost':'Close oblique image shows the opaque plug displaced outward from A07_J1 and cyan seated reference behind it.',
'virtual_assembly':'Bracket and both orange pins exist in both views; added cyan multi-part geometry is virtual. Coplanar translucency artifacts remain on bracket, but do not hide the evidence.',
'reflection_identity':'Normal reference identifies L01/L03/L06/L08/L12. Glare makes other colored lenses bright and the polished console has reflected images; reference is required, glare alone is ambiguous.',
'defocus_evidence':'Actual Unreal DOF makes G2 numbers and exact needle reading unreadable. Insufficient evidence is appropriate.',
'transparent_guard':'A07 case, label, lamp and ports remain visible through clear pane.',
'opaque_guard':'Opaque pane covers the whole A07 area; no alternate indicator reveals installation.',
'pcb_faults':'Top-down reference and fault image show reversed U1 orientation dot, one missing pin, empty C2 site and bridge at fixed pad pair 3/4. Simplified geometry, not electrical simulation.',
'pcb_ghost':'Empty U1 footprint remains visible through faint cyan case and pin geometry. Three opaque ICs remain in both images.',
'pcb_multiview':'Top and oblique images each show four opaque ICs and four cylindrical capacitors; labels have modest contrast but population is clear.'}
PENDING={
'left_centre_right':'True side viewpoints captured, but wheel edges and top bracket are cropped. Do not claim all scoped physical changes can be excluded.',
'bottom_middle_top':'Bottom-up viewpoint crops the wheels; the scoped whole-fixture invariance question needs wider supplementary evidence.',
'optical_invariance':'Localized illumination makes inactive lenses appear bright. Scene state is unchanged, but the requested per-image activation claim is not unambiguously answerable.'}

def shape(v):
    if isinstance(v,dict):return {k:shape(x) for k,x in v.items()}
    if isinstance(v,list):return {'type':'array','items':shape(v[0]) if v else 'requested values; do not infer length from this schema'}
    if isinstance(v,bool):return 'boolean'
    if isinstance(v,(int,float)):return 'number'
    return 'string'

def main():
    base=s.ROOT/'Dataset/Unified/Stage7_Revision_02';dest=s.ROOT/'Dataset/Unified/Stage7_AR_Revision_04'
    protected=r.read(s.OUT/'protected_checkpoint.json')
    changed=[f for f,h in protected.items() if not (s.ROOT/f).is_file() or r.sha(s.ROOT/f)!=h]
    assert not changed,changed
    r.approve(NOTES);reviews=r.read(s.OUT/'visual_reviews.json')
    model=[];inventory=[];images={};pending=[]
    for t in p.TASKS:
        if t['family'] not in NOTES:
            pending.append({'family':t['family'],'task_id':t['task_id'],'status':'manual_review_required','reason':PENDING[t['family']]});continue
        records=[r.record(n) for n in t['frames']];answer=r.ref.calculate(t,records)
        assert all(reviews[t['family']][k]==v for k,v in r.binding(t,records,answer).items())
        filenames=['images/'+Path(x['image']).name for x in records]
        item={'task_id':t['task_id'],'images':filenames,'question':t['question'],'fictional_rules':t['fictional_rules'],
              'required_response_format':{'type':'JSON object','fields':shape(answer['reference_answer'])}}
        if 'timestamps_ms' in t:item['timestamps_ms']=t['timestamps_ms']
        model.append(item)
        answer['answerability']='intentionally_insufficient' if t['rule'] in ['guard_hidden','defocus'] else 'visually_reviewed_answerable'
        gt={'task_id':t['task_id'],**answer,'ordered_images':filenames,'image_sha256':[x['png']['sha256'] for x in records],
            'validation':reviews[t['family']],'task_definition':t,'capture_records':records,'source_stage':'AR4','source_id':t['task_id']}
        r.write(s.DATA/'ground_truth'/(t['task_id']+'.json'),gt)
        inventory.append({'task_id':t['task_id'],'source_stage':'AR4','source_id':t['task_id'],'family':t['family'],'images':filenames,
            'ground_truth':'ground_truth/'+t['task_id']+'.json','environment':'pcb' if t['family'].startswith('pcb') else records[0]['configuration']['environment'],
            'reasoning_category':t['reasoning_category'],'AR_presence':answer['AR_presence_by_image'],'AR_type':answer['AR_type_by_image'],
            'comparison_group':t['group'],'seed':records[0]['configuration']['seed'],'status':'validated','answerability':answer['answerability']})
        images.update(zip(filenames,gt['image_sha256']))
    for name,names in {
      'ar_contact_sheet':['i_none','i_registered','i_wrong','i_world_left','i_drift_left','i_stale','i_empty','i_empty_virtual','i_exploded','i_depth','i_competing','i_partial_plug','g_elevated_side','g_assembly','pcb_empty','pcb_ghost'],
      'optical_pcb_contact_sheet':['v_normal','v_glare','v_shadow','v_flashlight','v_defocus','i_guard','i_obstruction','pcb_baseline','pcb_faults','pcb_baseline_angle'],
      'camera_proof_contact_sheet':['g_front','g_left','g_right','g_top_down','g_bottom_up','g_elevated_side','g_low']}.items():r.contact(names,s.DATA/(name+'.png'),width=640)
    stats={'validated_tasks':len(model),'AR_specific_tasks':sum(x['reasoning_category'].startswith('AR_') for x in inventory),
           'non_AR_controls':sum(x['reasoning_category'].startswith('non_AR') for x in inventory),'pending_tasks':pending,
           'unique_images':len(images),'actual_current_capture_records':sum((s.OUT/'records'/(f['key']+'.json')).exists() for f in p.FRAMES.values()),
           'render_attempts':len(r.read(s.OUT/'render_budget.json')['attempts']),
           'pending_verification_frames':[n for n,f in p.FRAMES.items() if not (s.OUT/'records'/(f['key']+'.json')).exists()],
           'preservation':{'files_checked':len(protected),'all_byte_identical':True},
           'limitations':['Four final layer/seed proof captures interrupted; new AR4 editor reset/upsert audit not completed. Earlier Stage7 actual seeded/editor tests remain preserved.',
             'Last saved-baseline presentation adjustment is syntax checked only; no new claim that it was executed in Unreal.',
             'Procedural stylized equipment; PCB geometry has no electrical simulation. No gearbox added.',
             'AR4 parameters and recorded evidence are reproducible; different-seed AR4 geometry still awaits editor proof.',
             'Some ghost surfaces show coplanar/translucency artifacts. No image was AI generated or retouched.']}
    r.write(s.DATA/'model_inputs.json',model);r.write(s.DATA/'manifest.json',{**stats,'inventory':inventory,'images':images});r.write(s.DATA/'validation_report.json',stats)
    bm=r.read(base/'manifest.json');inputs=r.read(base/'model_inputs.json');dest.mkdir(parents=True,exist_ok=True)
    for row,src in [(x,base) for x in bm['inventory']]+[(x,s.DATA) for x in inventory]:
        for path in row['images']+[row['ground_truth']]:
            target=dest/path;target.parent.mkdir(parents=True,exist_ok=True)
            if target.exists():assert r.sha(target)==r.sha(src/path)
            else:shutil.copy2(src/path,target)
    allimages={**bm['images'],**images};counts={**bm['stage_counts'],'AR4':len(model)}
    r.write(dest/'model_inputs.json',inputs+model)
    unified={'status':'validated_application_checkpoint','validated_tasks':len(inputs)+len(model),'stage_counts':counts,
       'unique_images':len(allimages),'images':allimages,'inventory':bm['inventory']+inventory,
       'model_inputs_sha256':r.sha(dest/'model_inputs.json'),'preserved_base':str(base.relative_to(s.ROOT)),
       'new_revision_validation':stats,'preservation':bm['preservation'],'evaluation_status':'No new API calls during integration.',
       'model_input_policy':bm['model_input_policy'],'pixel_policy':bm['pixel_policy']}
    r.write(dest/'manifest.json',unified);r.write(dest/'statistics.json',{k:v for k,v in unified.items() if k not in ['images','inventory']})
    r.write(s.OUT/'export_checkpoint.json',{'status':'exported_with_explicit_exclusions','dataset':str(dest),'statistics':stats})
    print(json.dumps({'unified_tasks':len(inputs)+len(model),**stats},indent=2))
if __name__=='__main__':main()
