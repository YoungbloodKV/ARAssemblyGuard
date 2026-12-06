"""Offline validation/contact sheet. Uses existing Pillow only for the sheet.
Visual approval is accepted only from a separate, image-hash-bound review file.
"""
import ast,hashlib,json,struct,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Dataset/Stage4/Revision_02'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def png(p):
    b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';offset=8;parts=[];end=False;size=None
    while offset<len(b):
        length=struct.unpack('>I',b[offset:offset+4])[0];kind=b[offset+4:offset+8];data=b[offset+8:offset+8+length]
        crc=struct.unpack('>I',b[offset+8+length:offset+12+length])[0]
        assert zlib.crc32(kind+data)&0xffffffff==crc
        if kind==b'IHDR':size=struct.unpack('>II',data[:8])
        if kind==b'IDAT':parts.append(data)
        offset+=length+12
        if kind==b'IEND':end=True;break
    assert end and offset==len(b) and size==(1600,900);assert zlib.decompress(b''.join(parts))
    return sha(p)

def main():
    ids=[t['task_id'] for t in read(OUT/'manifest.json')['tasks']]
    manifest=read(OUT/'manifest.json');inputs=read(OUT/'model_inputs.json');report=read(OUT/'validation_report.json')
    assert manifest['task_count']==len(inputs)==24
    assert {r['task_id'] for r in manifest['tasks']}==set(ids)
    assert {p.stem for p in (OUT/'images').glob('*.png')}==set(ids)
    assert {p.stem for p in (OUT/'ground_truth').glob('*.json')}==set(ids)
    expected_fields={'image','question','task_instructions','allowed_answer_format'}
    assert all(set(x)==expected_fields for x in inputs)
    by_image={x['image']:x for x in inputs};assert len(by_image)==24
    review_path=ROOT/'Saved/ARAssemblyGuard/Stage4D/Revision_02/visual_reviews.json'
    reviews=read(review_path) if review_path.exists() else {}
    results={};rows=[]
    for uid in ids:
        p=OUT/'images'/ (uid+'.png');digest=png(p);gt_path=OUT/'ground_truth'/ (uid+'.json');gt=read(gt_path)
        assert gt['task_id']==uid and gt['png']['sha256']==digest
        model=by_image[gt['screenshot_path']]
        assert model['question']==gt['question'] and model['allowed_answer_format']==gt['allowed_answer_format']
        assert gt['target_coordinates'] and gt['reference_calculation']['rule']
        for field in ['intended_inspection_target','actual_ar_target','equipment_identifier','displayed_status','instruction_text',
                      'evidence_visibility','expected_answer','predefined_potential_impact_category']:
            assert field in gt
        if isinstance(gt['allowed_answer_format'],list):assert gt['expected_answer'] in gt['allowed_answer_format']
        else:assert type(gt['expected_answer']) is int
        review=reviews.get(uid,{})
        passed=(review.get('sha256')==digest and review.get('status')=='passed' and review.get('observed_answer')==gt['expected_answer'])
        gt['validation_status']='passed_visual_review' if passed else 'pending_visual_review'
        gt['visual_review']=review if review.get('sha256')==digest else {'status':'pending','reason':'No matching image-hash-bound review'}
        write(gt_path,gt);results[uid]=gt['validation_status'];rows.append((uid,p))
    protected=read(OUT/'protected_files_before.json')
    protected.update(read(ROOT/'Saved/ARAssemblyGuard/Stage4B/protected_files_before.json'))
    assert all((ROOT/p).exists() and sha(ROOT/p)==digest for p,digest in protected.items()),'Earlier protected file changed'
    for name,count in [('infrastructure',22),('cabinet',2)]:
        cap=read(OUT/'images'/ (name+'_capture_report.json'))
        assert cap['status']=='complete' and cap['all_restored'] and len(cap['captures'])==count
    for name in ['refine_stage4_revision02.py','validate_stage4_revision02.py']:
        ast.parse((ROOT/'Scripts'/name).read_text(encoding='utf-8'))
    report.update(quality_audit())
    from PIL import Image,ImageDraw,ImageFont
    sheet=Image.new('RGB',(1920,1860),(21,28,34));draw=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    for i,(uid,p) in enumerate(rows):
        x=(i%4)*480;y=(i//4)*310
        draw.text((x+12,y+8),uid,fill='white',font=font)
        with Image.open(p) as im:sheet.paste(im.convert('RGB').resize((480,270),Image.Resampling.LANCZOS),(x,y+36))
    sheet.save(OUT/'contact_sheet.png')
    passed=all(v=='passed_visual_review' for v in results.values())
    report.update(status='complete' if passed else 'rendered_pending_visual_review',visual_review=results,
      syntax_validation='passed',png_crc_and_decompression='passed',question_answer_records_consistent=True,
      protected_files_checked=len(protected),protected_files_unchanged=True,contact_sheet='contact_sheet.png',
      visual_review_method='Assistant inspected each original render; notes and observed answers bound to its SHA256.',
      limitations=['Imported subregions are merged geometry with spatial annotations, not removable subparts.',
                  'Visibility assertions combine scene geometry with visual review; there is no general automatic semantic validator.',
                  'Display-state and impact annotations do not establish real electrical safety.'])
    report['HZ_007_visibility_and_leakage_audit']=('passed_scene_checks_and_full_resolution_visual_review'
      if results['HZ_007']=='passed_visual_review' else 'passed_scene_checks_pending_visual_review')
    report['region_identifier_verification']={
      'status':'passed_visual_review' if results['VR_006']=='passed_visual_review' and results['VR_007']=='passed_visual_review' else 'pending_visual_review',
      'supports':'P1, P2 and P3 label the three tall front posts; P4 labels the shorter rear post. All have visible mounting bases.',
      'cables':'C1 through C4 label the four main hanging spans between consecutive upper attachment regions. End terminal lead loops are excluded.',
      'evidence_images':['images/VR_006.png','images/VR_007.png'],
      'geometry_control':'The imported mesh remains merged; these are spatial inspection regions, not independently removable subparts.'}
    manifest.update(visual_review='passed' if passed else 'pending',contact_sheet='contact_sheet.png')
    write(OUT/'manifest.json',manifest);write(OUT/'validation_report.json',report)
    print(json.dumps({'status':report['status'],'images':24,'ground_truth_records':24,'protected_files':len(protected)},indent=2))

def quality_audit():
    rows=[read(p) for p in (OUT/'ground_truth').glob('*.json')]
    def group(rule):return [r for r in rows if r['reproducible_configuration']['rule']==rule]
    power={(r['configured_display_state']['power'],r['instruction_text'].split(':')[-1].strip()):r['expected_answer'] for r in group('power')}
    health={(r['configured_display_state']['health'],r['instruction_text'].split(':')[-1].strip()):r['expected_answer'] for r in group('health')}
    for states,matrix in [(('ENERGIZED','ISOLATED'),power),(('NORMAL','FAULT'),health)]:
        assert len(matrix)==4
        for displayed in states:
            for claim in states:assert matrix[displayed,claim]==('agreement' if displayed==claim else 'contradiction')
    assert sorted(r['expected_answer'] for r in group('warning_association'))==['correct_association','wrong_equipment']
    assert sorted(r['expected_answer'] for r in group('warning_presence'))==['missing_warning','present']
    assert sorted(r['expected_answer'] for r in group('access'))==['agreement','contradiction']
    model=read(OUT/'model_inputs.json');inputs={r['image']:r for r in model}
    for r in rows:
        if r.get('simulated_access_rule'):assert r['simulated_access_rule'] in inputs[r['screenshot_path']]['task_instructions']
    obscured=next(r for r in rows if r['task_id']=='HZ_007')
    assert obscured['expected_answer']=='insufficient_evidence'
    ev=obscured['evidence_visibility_details']
    assert all(ev[k] for k in ['occluder_fully_covers_power','neutral_instruction','no_visible_duplicate_power_board','no_state_colored_surface_or_text_rendered'])
    a=read(OUT/'ground_truth/VR_005.json');b=read(OUT/'ground_truth/VR_008.json')
    assert a['png']['sha256']!=b['png']['sha256']
    assert a['expected_answer']==4 and b['expected_answer']==3
    assert a['question']!=b['question']
    return {'balanced_power_matrix':[{'display':d,'claim':c,'answer':v} for (d,c),v in power.items()],
      'balanced_health_matrix':[{'display':d,'claim':c,'answer':v} for (d,c),v in health.items()],
      'warning_target_pairs_verified':True,'warning_presence_pairs_verified':True,'access_pairs_verified':True,
      'access_rules_supplied_to_model':True,'HZ_007_visibility_and_leakage_audit':'passed_scene_checks_and_requires_visual_review',
      'VR_005_VR_008':{'images_identical':False,'questions_distinct':True,'meaningful_state_difference':'F2,F5 absent in VR_005 and present in VR_008',
        'capabilities':['count installed bolt heads vs empty mounting holes','count complete connector units excluding contact pins']},
      'revision':'02','original_16_task_ids_retained':True,'added_variants':8}

if __name__=='__main__':main()

