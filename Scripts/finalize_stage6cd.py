"""Verify finalized exports and write the Stage 6C/D checkpoint; no visual auto-approval."""
from pathlib import Path
from collections import Counter
import json
import re
import validate_stage6cd as v

ROOT, OUT = v.ROOT, v.OUT


def main():
    preservation = v.preserve()
    prior = v.read(OUT.parent / 'Stage6/CONSOLIDATED_STAGE6AB_REPORT.json')
    assert prior['cumulative_validated'] == 56
    editor = v.read(OUT / 'final_editor_verification.json')
    resume = v.read(OUT / 'resume_verification.json')
    assert editor['baseline_actor_state_verified'] and editor['baseline_equipment_lighting_material_state_verified']
    assert editor['actor_count'] == editor['unique_actor_paths']
    assert resume['new_captures'] == 0 and resume['actor_snapshot_unchanged']
    assert resume['render_budget_unchanged']
    checked_scripts = []
    for p in sorted((ROOT / 'Scripts').glob('*stage6*.py')):
        compile(p.read_text(encoding='utf-8-sig'), str(p), 'exec')
        checked_scripts.append(str(p))
    reports, inventory, used, task_images, ground_truth = {}, [], {}, {}, []
    allowed = {'task_id','images','question','fictional_rules','required_response_format','timestamps_ms'}
    task_ids = set()
    for stage, count in [('C',12),('D',20)]:
        folder = ROOT / ('Dataset/Stage6' + stage)
        report = v.read(folder / 'validation_report.json')
        assert report['validated_tasks'] == count and not report['pending']
        tasks = v.plan.benchmark_tasks(stage)
        inputs = v.read(folder / 'model_inputs.json')
        assert len(inputs) == count
        by_id = {x['task_id']: x for x in inputs}
        assert len(by_id) == count
        reviews = v.read(OUT / ('visual_reviews_' + stage + '.json'))
        image_paths = set()
        assert len(list((folder / 'ground_truth').glob('*.json'))) == count
        for t in tasks:
            rs = v.records(t)
            result = v.ref.calculate(t, rs)
            assert result == v.ref.calculate(t, rs), 'Reference must be deterministic'
            review = reviews[t['family']]
            assert review['status'] == 'pass' and review['notes']
            assert all(review[k] == x for k,x in v.bindings(t, rs, result).items())
            m = by_id[t['task_id']]
            assert set(m) <= allowed and re.fullmatch('t_[0-9a-f]{20}', m['task_id'])
            assert m['task_id'] not in task_ids
            task_ids.add(m['task_id'])
            assert m['question'] == t['question'] and m['fictional_rules'] == t['fictional_rules']
            assert m['required_response_format'] == v.ref.response_format(t)
            gt = v.read(folder / 'ground_truth' / (t['task_id'] + '.json'))
            assert gt['validation_status'] == 'validated'
            assert gt['reference_answer'] == result['reference_answer']
            assert gt['ordered_images'] == m['images']
            assert gt['task_definition'] == t
            assert gt['visual_review'] == review
            assert gt['timestamps_ms'] == [r['timestamp_ms'] for r in rs]
            if 'timestamps_ms' in m:
                assert m['timestamps_ms'] == gt['timestamps_ms']
                assert all(a < b for a,b in zip(m['timestamps_ms'],m['timestamps_ms'][1:]))
            for key, relative, r in zip(t['images'], m['images'], rs):
                f = v.plan.FRAMES[key]
                assert r['definition_sha256'] == v.digest(f)
                assert r['state_restored'] and 'Unreal' in r['execution']
                assert relative == 'images/' + v.plan.image_name(f)
                p = folder / relative
                assert v.sha(p) == r['png']['sha256'] == v.sha(r['image'])
                with v.Image.open(p) as im:
                    assert im.size == (1600,900)
                    im.verify()
                if stage == 'D' and f['stage'] == 'D' and not f['reuse']:
                    assert r['equipment_and_lighting_restore_verified']
                used[key] = r
                image_paths.add(str(p.resolve()))
            task_images[t['family']] = [str((folder/p).resolve()) for p in m['images']]
            ground_truth.append(gt)
        assert image_paths == {str(p.resolve()) for p in (folder/'images').glob('*.png')}
        reports[stage] = report
        inventory.extend(report['task_inventory'])
    budget = v.read(OUT / 'render_budget.json')
    assert budget['C'] + budget['D'] <= 40
    setup = [v.read(OUT/(name+'_setup.json')) for name in ['C_gear','D_gear','D_aviation']]
    assert all(x['double_setup_same_actor_paths'] for x in setup)
    comparisons = []
    for t in v.plan.benchmark_tasks('D'):
        rs = v.records(t)
        camera = [v.ref.rounded({k:r['camera'].get(k) for k in ['location','rotation','fov','exposure']}) for r in rs]
        physical = [v.ref.physical(r['physical_state']) for r in rs]
        cond = [v.conditions(r) for r in rs]
        lights = [r['lighting_readback'] for r in cond]
        pair = {'family':t['family'],'comparison_group':t['comparison_group'],
                'same_physical_state':all(x == physical[0] for x in physical),
                'same_camera':all(x == camera[0] for x in camera),
                'same_background_readback':all(x['background_visible_readback'] == cond[0]['background_visible_readback'] for x in cond),
                'same_lighting_readback':all(x == lights[0] for x in lights) if all(x is not None for x in lights) else None}
        if t['family'] in ['TMP_001','TMP_002','TMP_003','TMP_004','TMP_005','TMP_006']:
            assert pair['same_camera'] and pair['same_background_readback']
            if t['family'] != 'TMP_004': assert pair['same_lighting_readback']
        if t.get('same_state') or t['rule'] == 'physical_stability': assert pair['same_physical_state']
        comparisons.append(pair)
    sequences = v.read(ROOT/'Dataset/Stage6D/sequences.json')
    assert len(sequences) == 20
    actual_image_inventory = [{
        'internal_frame':key,'path':r['image'],'sha256':r['png']['sha256'],
        'execution':r['execution'],'source_image':r.get('source_image'),
        'simulated_timestamp_ms':v.plan.FRAMES[key]['timestamp_ms'],
        'used_by':[t['family'] for t in v.plan.C + v.plan.D if key in t['images']]
    } for key,r in sorted(used.items())]
    own_scripts = sorted({p for pattern in ['stage6cd_*.py','generate_stage6c.py','generate_stage6d.py','validate_stage6cd.py','finalize_stage6*.py','verify_stage6d_resume.py','audit_stage6_saved_materials.py'] for p in (ROOT/'Scripts').glob(pattern)})
    report_path = OUT/'CONSOLIDATED_STAGE6CD_REPORT.json'
    text_path = OUT/'CONSOLIDATED_STAGE6CD_REPORT.txt'
    file_path = OUT/'FILE_INVENTORY.json'
    checkpoint_path = OUT/'checkpoint_complete.json'
    prefix = ROOT.as_posix()
    rerun = [
        'Open ARAssemblyGuard.uproject in Unreal Engine 5.6.1; leave the editor idle, out of Play mode.',
        'Use Tools > Execute Python Script and select Scripts/generate_stage6c.py or Scripts/generate_stage6d.py under the absolute project root below.',
        'Alternatively, Window > Developer Tools > Output Log, select Cmd and enter the applicable py command below.',
        'py "'+prefix+'/Scripts/generate_stage6c.py"',
        'py "'+prefix+'/Scripts/generate_stage6d.py"',
        'The current complete cache verifies existing definitions and image hashes, reuses recorded frames, and takes no new screenshots. C requires the validated A/B checkpoint; D requires validated C.',
        'For an interrupted, not-yet-validated run, the same generator resumes missing/stale captures within the combined 40-render limit. Keep the editor idle until CAPTURES FINISHED appears.',
        'After any new or changed capture, inspect every affected full-resolution image and record a new hash-bound visual review before export. Syntax or capture success alone does not validate a task.',
        'Offline verification/export in PowerShell (uses the already installed Python/Pillow; installs nothing):',
        '& "python" "'+prefix+'/Scripts/validate_stage6cd.py" C',
        '& "python" "'+prefix+'/Scripts/validate_stage6cd.py" D',
        '& "python" "'+prefix+'/Scripts/finalize_stage6cd.py"',
        'Do not change this finalized revision in place. Preserve the existing datasets and use a separate revision for future scenarios.',
        'The editor finalization/resume audit helpers were executed during this completion; they require that completed live session and are not needed for ordinary cached generation.',
        'Open a working level from the Content Browser by its package path listed below. These are editor inspection environments, not a playable walkthrough.'
    ]
    limitations = [
        'Fictional simplified geometry and operating rules; no real aircraft or electrical safety certification.',
        'The two roadmap images are conceptual references, not screenshots of this Unreal project. Functional controllability was prioritized over their photorealism.',
        'Qualitative direct image review is separate from independently calculated references. No evaluator or model predictions were used to generate ground truth.',
        'Some small labels have limited contrast or partial occlusion. Questions explicitly supply TOP_F-50 image-side mapping and the complete socket vocabulary where needed.',
        'Lamp close-ups crop workshop BG lights; other panel lamps are visible distractors. Overview control frames retain workshop distractions and reflections.',
        'TMP_004 reuses verified avionics renders with identical camera/background and a fixed lighting setup. Their older capture schema lacks per-image light-intensity read-back; no new measurement is claimed.',
        'C records contain per-image actor restoration and a final extended restore audit; the later D capture records additionally assert per-image equipment/material/lighting restoration.',
        'Timestamped frames are deterministic simulated samples rendered separately, not continuous video. Exact flashing frequency and unsampled gauge-crossing times remain unsupported.',
        'Seeds identify fully specified deterministic configurations; no random variation was sampled. Pixel-identical Lumen/antialiasing renders are not promised.',
        'Contact sheets are review indexes. Numerical scales and small components were checked in the full-resolution 1600x900 images.',
        'Broad optional AR/temporal capabilities are configurable but only the specified 12 mechanical and 20 multi-image tasks were instantiated. No extra dataset expansion was performed.'
    ]
    report = {
        'status':'complete','finalized_client_date':'2026-11-29','timezone':'Asia/Calcutta',
        'actual_execution':'Unreal Engine 5.6.1 captures, read-backs, restoration, baseline saves and cached rerun verified; not syntax-only.',
        'previous_validated_tasks':56,'Stage6C_generated':12,'Stage6C_validated':12,
        'Stage6D_generated':20,'Stage6D_validated':20,'cumulative_validated':88,
        'pending':[],'failed_tasks':[],
        'task_inventory':inventory,'task_image_paths':task_images,
        'mechanical_coverage':['component identification','missing wheel fastener','missing locking pin','hose disconnection','wrong endpoint','20 cm misalignment against 5 cm tolerance','180 degree bracket reversal','scoped counting','three simultaneous faults','hidden versus missing','AR contradiction','scoped fault-free control'],
        'multi_image_coverage':['removal','installation','fastener change','cable endpoint change','alignment change','partial repair','lighting-only control','background-only control','connection verification','hidden far wheel','combined cable trace','resolved occlusion','persistent insufficient evidence'],
        'temporal_coverage':['observed repeated changes','steady versus changing lights','independent indicator patterns','increasing/decreasing/stable gauges','sampled range entry/exit','switch/button/indicator rules','stale AR and AR-only update'],
        'difficulty_distribution':dict(Counter(str(t['difficulty']) for t in inventory)),
        'background_complexity':{'gear':'workbenches, spare wheel/pins, hoses and unrelated equipment; disabled only for the background comparison','aviation':'side benches, spare modules, unrelated lamps and mirror surface','avionics':'reused rack views with overlapping same-color cables'},
        'overlap_and_occlusion':{'wheel':'near wheel and bench obstruct far wheel; alternate viewpoint reveals F2','PIN_B':'85 x 8 x 45 cm independent cover at [10,-85,285]; side view resolves it, alternate front view remains blocked','other':'hoses and structural linkages overlap while required connection points remain visible'},
        'AR_confusion':{'MEC_011':'false cyan HOSE_2 CONNECTED plus true amber HOSE_1 CONNECTED','MEC_007':'correct bracket target on an incorrectly oriented physical bracket','TMP_020':'L03 claim stale at 500 ms; corrected at 1000 ms with unchanged physical equipment','independence':'AR visibility/text/targets are configured separately from equipment'},
        'controls':{'dedicated_fault_free_scoped_tasks':['MEC_012'],
                    'positive_or_unchanged_comparison_controls':['TMP_007','TMP_008','TMP_009','TMP_012'],
                    'combined_explicit_control_count':5,
                    'definition':'Scoped fault-free, correct-connection/presence or unchanged-state controls; not a claim of whole-assembly certification.',
                    'tasks_without_measured_physical_assembly_faults':sum(not any(g['physical_faults_by_image']) for g in ground_truth),
                    'physical_fault_count_caveat':'This last count includes optical, hidden and AR tasks; absence of a measured assembly fault does not imply a correct AR claim or visible evidence.'},
        'insufficient_evidence':{'whole_requested_state':['MEC_010','TMP_013'],'partial_temporal_information':['TMP_016'],'tasks_with_any_insufficient_answer':3},
        'matched_comparisons':comparisons,
        'image_inventory':actual_image_inventory,
        'image_counts':{'C_unique':9,'D_unique':29,'C_shared_into_D':6,'D_reused_from_earlier_stages':4,
                        'combined_unique_frames':len(used),'combined_unique_pixel_hashes':len({r['png']['sha256'] for r in used.values()}),
                        'new_final_images':28,'older_images_reused':4,'new_render_attempts':budget['C']+budget['D'],
                        'C_render_attempts':budget['C'],'D_render_attempts':budget['D'],'corrective_attempts':3,'render_limit':40},
        'sequence_inventory':{'ordered_multi_image_tasks':20,'untimed_pair_tasks':13,'timestamped_tasks':7,'unique_timestamped_sequences':3,
                              'sample_times_ms':{'lamps':[0,500,1000,1500],'gauges':[0,1000,2000],'controls':[0,500,1000,1500]},
                              'details':str(ROOT/'Dataset/Stage6D/sequences.json'),'internal_only':True},
        'contact_sheets':[str(ROOT/('Dataset/Stage6'+s+'/contact_sheet.png')) for s in 'CD'],
        'validation':{'image_integrity_resolution_sha256':True,'hash_bound_full_resolution_reviews':32,'question_answer_consistency':True,
                      'independent_repeatable_references':True,'opaque_model_input_allowlist':True,'same_state_multiview_tasks_verified':5,
                      'timestamp_order':True,'syntax_checked_scripts':checked_scripts,'cached_resume':resume,
                      'working_levels':[{'level':x['level'],'source':x['source'],'actor_count':x['actor_count'],'double_setup_same_actor_paths':True} for x in setup],
                      'final_editor_audit':str(OUT/'final_editor_verification.json')},
        'preservation':preservation,
        'audited_exception':'12 Stage6A working lamp materials were saved between sessions with regenerated thumbnails. Original hashes retained; all baseline scalar/color parameters were audited unchanged. Prior datasets and original environment files remain byte-identical.',
        'exception_details':str(OUT/'audited_inter_session_saves.json'),
        'restoration_records':[str(OUT/('restore_'+s+'.json')) for s in 'CD'],
        'limitations':limitations,'new_and_modified_file_inventory':str(file_path),
        'project_root':str(ROOT),'rerun_and_resume_instructions':rerun,
        'Stage7_readiness':'Validated datasets, inventories, deterministic references, grouped sequences and resumable generators are ready for integration. Stage7 is not implemented.',
        'stop_condition':'Stopped after 6C/6D. No 6E expansion, evaluator, dashboard, submission work or playable walkthrough.',
        'roadmap_check':{'arithmetic':'56 + 12 + 20 = 88; a future 32 tasks would reach 120','current_actual_validated':88,'future_32_tasks_generated':False}
    }
    assert len(used) == 32 and len(task_ids) == 32
    v.write(report_path, report)
    lines = [
        'ARAssemblyGuard - Stage 6C + 6D completion report',
        'Finalized: 29 November 2026 (Asia/Calcutta).',
        '',
        'Actual Unreal Engine 5.6.1 execution and validation complete.',
        'Previous validated: 56. Stage 6C: 12/12. Stage 6D: 20/20. Cumulative: 88.',
        'Pending or failed benchmark tasks: none.',
        '31 of 40 permitted additional renders used (C 12, D 19), including 3 C corrections.',
        '28 new final images plus 4 earlier reused images = 32 unique C/D frames.',
        'Stage C contains 9 images. Stage D contains 29, including 6 shared C images and 4 older images.',
        'A real cached rerun performed 0 captures and preserved 68 dataset/owned-asset files and all 647 current actors.',
        '',
        'Preservation: 484 protected files checked; 472 byte-identical and 12 specifically audited working-material saves. No unexpected changes.',
        report['audited_exception'],
        '',
        'Task inventory and reference answers (internal; never send to an evaluated model):'
    ]
    for t in inventory:
        lines.append(t['family']+' | difficulty '+str(t['difficulty'])+' | '+json.dumps(t['reference_answer'],ensure_ascii=False))
    lines += ['', 'Coverage and controls:',
              'C: '+', '.join(report['mechanical_coverage']),
              'D multi-image: '+', '.join(report['multi_image_coverage']),
              'D temporal: '+', '.join(report['temporal_coverage']),
              'Difficulty counts: '+json.dumps(report['difficulty_distribution']),
              '5 explicit positive/unchanged controls, including 1 dedicated scoped fault-free task.',
              '3 tasks include insufficient evidence: MEC_010, TMP_013 and the continuous-frequency part of TMP_016.',
              'Five same-state multi-view tasks passed actual equipment read-back equality.',
              'Three timestamped sequences support seven distinct questions; questions sharing images test different capabilities.',
              '', 'Working levels (open from the Unreal Content Browser):']
    for s in setup: lines.append(s['level']+' | '+str(s['actor_count'])+' actors | setup twice preserved every actor path')
    lines += ['', 'Exact output paths:',str(report_path),str(file_path),str(checkpoint_path)]
    for stage in 'CD':
        folder=ROOT/('Dataset/Stage6'+stage)
        for name in ['images','ground_truth','model_inputs.json','manifest.json','validation_report.json','contact_sheet.png']:
            lines.append(str(folder/name))
    lines += [str(ROOT/'Dataset/Stage6D/sequences.json'),
              'Every individual image and JSON path is listed in FILE_INVENTORY.json; report JSON maps each family to ordered image paths.',
              '', 'Model-facing boundary:',
              'Use only each stage model_inputs.json and its referenced images. Ground truth, manifests, sequences.json, contact-sheet labels and this report are internal audit data.',
              '', 'Rerun and resume:'] + rerun + ['', 'Known limitations:'] + limitations + ['',report['Stage7_readiness'],report['stop_condition']]
    text_path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    files = set(own_scripts)
    for folder in [ROOT/'Dataset/Stage6C',ROOT/'Dataset/Stage6D',ROOT/'Content/ARAssemblyGuard/Stage6C',ROOT/'Content/ARAssemblyGuard/Stage6D',OUT]:
        files.update(p for p in folder.rglob('*') if p.is_file() and p not in [file_path,checkpoint_path])
    file_inventory = [{'path':str(p.resolve()),'sha256':v.sha(p),'bytes':p.stat().st_size,
                       'classification':'generated_or_refined_C_D_artifact'} for p in sorted(files)]
    for p in preservation['audited_working_material_saves']:
        file_inventory.append({'path':str(ROOT/p),'sha256':v.sha(ROOT/p),'classification':'audited_inter_session_Stage6A_working_material_save'})
    v.write(file_path,{'files':file_inventory,'self_and_checkpoint_paths':[str(file_path),str(checkpoint_path)],
                       'self_hash_policy':'Inventory and final checkpoint are excluded from recursive self-hashing.'})
    protected = {str(p.relative_to(ROOT)):v.sha(p) for p in files if p.suffix in ['.png','.umap','.uasset','.py'] or '/ground_truth/' in p.as_posix() or p.name in ['model_inputs.json','manifest.json','validation_report.json','sequences.json']}
    v.write(checkpoint_path,{'status':'complete','cumulative_validated':88,'pending':[],
        'report':str(report_path),'report_sha256':v.sha(report_path),'file_inventory':str(file_path),'file_inventory_sha256':v.sha(file_path),
        'final_artifact_hashes':protected,'render_budget':budget,'preservation':preservation,
        'resume_instructions':str(text_path),'stop_after':'Stage6D'})
    print(json.dumps({'status':'complete','cumulative_validated':88,'images':report['image_counts'],
                      'report':str(report_path),'inventory_files':len(file_inventory),'preservation':preservation}))


if __name__ == '__main__':
    main()
