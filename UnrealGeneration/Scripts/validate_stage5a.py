"""Offline Stage5A integrity checks, state comparison and contact-sheet composition.
Requires only the Pillow already present on this workstation. Does not render UE.
Visual review is external, explicitly authored and bound to each PNG hash.
"""
import ast,hashlib,json,math,struct,zlib
from pathlib import Path
import stage5_spec as spec
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'Saved/ARAssemblyGuard/Stage5A'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.write_text(json.dumps(d,indent=2),encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def png(p):
    b=p.read_bytes();assert b[:8]==b'\x89PNG\r\n\x1a\n';offset=8;parts=[];end=False
    while offset<len(b):
        n=struct.unpack('>I',b[offset:offset+4])[0];kind=b[offset+4:offset+8];data=b[offset+8:offset+8+n]
        assert zlib.crc32(kind+data)&0xffffffff==struct.unpack('>I',b[offset+8+n:offset+12+n])[0]
        if kind==b'IHDR':assert struct.unpack('>II',data[:8])==(1600,900)
        if kind==b'IDAT':parts.append(data)
        offset+=n+12
        if kind==b'IEND':end=True;break
    assert end and offset==len(b) and zlib.decompress(b''.join(parts));return sha(p)
def vecsub(a,b):return [x-y for x,y in zip(a,b)]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def unit(a):return [x/math.sqrt(dot(a,a)) for x in a]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def project(camera,point):
    c=spec.CAMERAS[camera];forward=unit(vecsub(c['target'],c['position']));right=unit(cross([0,0,1],forward));up=cross(forward,right)
    d=vecsub(point,c['position']);focal=800/math.tan(math.radians(c['fov']/2));depth=dot(d,forward)
    return [800+focal*dot(d,right)/depth,450-focal*dot(d,up)/depth]
def comparison_readiness(records):
    def equipment(uid):
        r=records[uid]['actual_scene_state']
        return {'lamps':r['lamps'],'switches':r['switches'],'buttons':r['buttons'],
          'gauges':{g:{k:v[k] for k in ['angle_degrees','reading','units']} for g,v in r['gauges'].items()}}
    pairs=[
      ('lamps_on_off','AV_001','AV_002','same_view_changed_lamps'),
      ('lighting_invariance','AV_003','AV_004','same_equipment_changed_lighting'),
      ('analog_reading_changes','AV_006','AV_007','same_view_changed_gauges'),
      ('reflection_control','AV_009','AV_010','same_view_changed_lamps'),
      ('overview_to_closeup','AV_002','AV_005','same_equipment_changed_camera'),
      ('directional_inspection','AV_002','AV_011','same_equipment_changed_camera_and_lighting'),
      ('partial_occlusion','AV_005','AV_012','same_equipment_changed_occlusion_and_ar'),
      ('control_positions','AV_001','AV_008','changed_controls_and_camera')]
    result=[]
    for name,a,b,relation in pairs:
        ra,rb=records[a],records[b];sa,sb=equipment(a),equipment(b)
        same=sa==sb
        if relation.startswith('same_equipment'):assert same
        ca=ra['actual_scene_state']['cameras'][ra['camera']];cb=rb['actual_scene_state']['cameras'][rb['camera']]
        if relation.startswith('same_view') or name in ['lighting_invariance','partial_occlusion']:assert ca==cb
        changes={k:[uid for uid in sa[k] if sa[k][uid]!=sb[k][uid]] for k in sa}
        if name=='analog_reading_changes':assert changes['gauges']==['G1','G2','G3']
        result.append({'group_id':name,'images':[a,b],'relation':relation,'same_equipment_state':same,
          'same_camera_pose_fov_exposure':ca==cb,'changed_equipment_identifiers':changes,
          'image_sha256':{uid:records[uid]['png']['sha256'] for uid in [a,b]}})
    outside=[]
    for uid,g in records['AV_007']['actual_scene_state']['gauges'].items():
        lo,hi=spec.GAUGES[uid]['nominal']
        if not lo<=g['reading']<=hi:outside.append({'gauge':uid,'reading':g['reading'],'fictional_nominal_band':[lo,hi]})
    assert len(outside)==3
    ready={'stage':'5A','purpose':'Future comparison/fault-generation architecture, not model evaluation',
      'deterministic_seed':spec.SEED,'comparison_groups':result,
      'state_fingerprints':{uid:hashlib.sha256(json.dumps(equipment(uid),sort_keys=True).encode()).hexdigest() for uid in records},
      'independent_control_identifiers':{'lamps':list(spec.LAMPS),'gauges':list(spec.GAUGES),'switches':list(spec.SWITCHES),'buttons':list(spec.BUTTONS)},
      'simultaneous_state_evidence':{'AV_003':'Nine active lamps, mixed switch states and one pressed button.',
        'AV_007':outside,'AV_008':'Alternating toggle positions and two simultaneous depressed buttons.'},
      'future_rule_definitions':spec.FICTIONAL_RULES['future_consistency_checks'],
      'reference_policy':'Use actual needle transforms, emission parameters and control geometry. Apply only explicitly supplied fictional rules. Reflections never add physical indicators.',
      'evidence_policy':'Pair a challenging view with a clear view when needed. Partial occlusion can leave indirect-light cues; do not automatically assign insufficient_evidence.',
      'questions_generated':False,'model_predictions_or_scores_generated':False}
    write(OUT/'comparison_groups.json',{'groups':result})
    write(OUT/'automation_readiness.json',ready)
    return {'verified_comparison_groups':len(result),'lighting_invariance_confirmed':True,'same_state_multiple_cameras_confirmed':True,
      'simultaneous_out_of_nominal_gauges_in_AV_007':outside,'model_evaluation_implemented':False}
def main():
    from PIL import Image,ImageDraw,ImageFont,ImageStat
    capture=read(OUT/'capture_report.json');build=read(OUT/'build_report.json');report=read(OUT/'verification_report.json')
    assert capture['status']=='complete' and capture['all_restored'] and len(capture['captures'])==12
    assert build['second_build_same_actor_identities'] and build['unique_actor_ids']
    reviews=read(OUT/'visual_reviews.json') if (OUT/'visual_reviews.json').exists() else {}
    records={};visual={};paths=[]
    for job in spec.BASELINES:
        uid=job['id'];path=OUT/'images'/(uid+'.png');digest=png(path);r=read(OUT/'configurations'/(uid+'.json'))
        assert r['png']['sha256']==digest and r['configuration']==job['config']
        for g,actual in r['actual_scene_state']['gauges'].items():
            v=actual['needle_world_up'];angle,value=spec.reading_from_direction(g,v[0],v[2])
            assert abs(value-actual['reading'])<.001 and abs(value-r['configuration']['gauges'][g])<.001
        for g,p in r['configuration']['lamps'].items():assert r['actual_scene_state']['lamps'][g]['on']==p['on']
        assert r['actual_scene_state']['switches']==r['configuration']['switches']
        assert r['actual_scene_state']['buttons']==r['configuration']['buttons']
        review=reviews.get(uid,{})
        passed=review.get('sha256')==digest and review.get('status')=='passed'
        r['visual_review']=review if passed else {'status':'pending'};write(OUT/'configurations'/(uid+'.json'),r)
        records[uid]=r;visual[uid]='passed' if passed else 'pending';paths.append(path)
    protected=read(OUT/'protected_files_before.json')
    assert all((ROOT/p).exists() and sha(ROOT/p)==h for p,h in protected.items()),'Earlier work changed'
    for name in ['stage5_spec.py','stage5_aviation.py','create_aviation_scene.py','validate_stage5a.py']:ast.parse((ROOT/'Scripts'/name).read_text())
    def equipment(uid):return {k:records[uid]['actual_scene_state'][k] for k in ['lamps','gauges','switches','buttons']}
    assert equipment('AV_003')==equipment('AV_004'),'Low light must not change equipment state'
    for k in ['gauges','switches','buttons','lighting','cameras']:
        assert records['AV_009']['actual_scene_state'][k]==records['AV_010']['actual_scene_state'][k]
    readiness=comparison_readiness(records)
    # These image metrics support visual review; they do not infer task answers.
    metrics={}
    with Image.open(OUT/'images/AV_001.png') as off,Image.open(OUT/'images/AV_002.png') as on:
        for uid in spec.SELECTED:
            x,y=project('Overview',spec.LAMPS[uid]['position']);box=(round(x-6),round(y-6),round(x+6),round(y+6))
            a=ImageStat.Stat(off.convert('RGB').crop(box)).mean;b=ImageStat.Stat(on.convert('RGB').crop(box)).mean
            metrics[uid]={'center_px':[x,y],'off_mean_rgb':a,'on_mean_rgb':b,'mean_absolute_rgb_change':sum(abs(q-p) for p,q in zip(a,b))/3}
            assert metrics[uid]['mean_absolute_rgb_change']>5,'Lamp state not distinguishable in render: '+uid
    with Image.open(OUT/'images/AV_003.png') as normal,Image.open(OUT/'images/AV_004.png') as low:
        normal_mean=ImageStat.Stat(normal.convert('L')).mean[0];low_mean=ImageStat.Stat(low.convert('L')).mean[0]
        assert low_mean<normal_mean
    reflection_metrics={}
    with Image.open(OUT/'images/AV_009.png') as on,Image.open(OUT/'images/AV_010.png') as off:
        for uid in spec.SELECTED:
            p=list(spec.LAMPS[uid]['position']);p[2]=12-p[2]
            x,y=project('Reflection',p)
            if 8<x<1592 and 8<y<892:
                box=(round(x-6),round(y-6),round(x+6),round(y+6))
                a=ImageStat.Stat(off.convert('RGB').crop(box)).mean;b=ImageStat.Stat(on.convert('RGB').crop(box)).mean
                reflection_metrics[uid]={'predicted_mirror_image_px':[x,y],'off_mean_rgb':a,'on_mean_rgb':b,'mean_absolute_rgb_change':sum(abs(q-p) for p,q in zip(a,b))/3}
    sheet=Image.new('RGB',(1920,930),(18,25,32));draw=ImageDraw.Draw(sheet);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',20)
    for i,path in enumerate(paths):
        x=(i%4)*480;y=(i//4)*310;draw.text((x+10,y+6),path.stem,fill='white',font=font)
        with Image.open(path) as im:sheet.paste(im.convert('RGB').resize((480,270),Image.Resampling.LANCZOS),(x,y+36))
    sheet.save(OUT/'contact_sheet.png')
    complete=all(v=='passed' for v in visual.values())
    reflection_review=read(OUT/'reflection_review.json') if (OUT/'reflection_review.json').exists() else {}
    reflection_verified=(reflection_review.get('status')=='passed' and all(reflection_review.get('image_hashes',{}).get(uid)==records[uid]['png']['sha256'] for uid in ['AV_009','AV_010']))
    report.update(status='complete' if complete and reflection_verified else 'rendered_pending_visual_review',visual_review=visual,
      reflection_verified=reflection_verified,reflection_review=reflection_review,reflection_pixel_metrics=reflection_metrics,
      syntax_validation='passed',png_crc_dimensions_decompression='passed',protected_files_checked=len(protected),protected_files_unchanged=True,
      actual_needle_angles_match_readings=True,lighting_preserves_equipment_state=True,actor_identity_preserved_on_rebuild=True,
      selected_lamp_pixel_metrics=metrics,normal_image_mean_luminance=normal_mean,low_light_image_mean_luminance=low_mean,
      contact_sheet=str(OUT/'contact_sheet.png'),limitations=['Simplified fictional instruments, not certified aircraft equipment.',
       'Lumen reflections are view-dependent; verified only for the supplied reflection camera and baseline lighting.',
       'AV_004 has intentionally low-contrast control geometry. AV_009-011 have specular/shadow ambiguity and need clear comparison views for precise readings.',
       'AV_012 partially occludes L03 but retains green indirect-light cues; it is not a fully blinded lamp-state example.',
       'Visual checks are specific to these baseline renders. No general visual evaluator or benchmark task dataset is implemented.'],
      automation_readiness=readiness,
      clear_inspection_views=['AV_001','AV_002','AV_003','AV_005','AV_006','AV_007','AV_008'],
      deliberately_challenging_views=['AV_004','AV_009','AV_010','AV_011','AV_012'],
      requirement_evidence={'active_vs_colored_inactive_lenses':['AV_001','AV_002','AV_005'],
        'real_vs_reflected_indicators':['AV_009','AV_010'],'gauge_scale_and_needle_accuracy':['AV_006','AV_007'],
        'toggle_positions_and_push_button_travel':['AV_008'],'controlled_glare_and_shadows':['AV_009','AV_010','AV_011'],
        'multiple_simultaneous_states':['AV_003','AV_007','AV_008'],'lighting_preserves_states':['AV_003','AV_004']})
    write(OUT/'verification_report.json',report)
    write(OUT/'manifest.json',{'stage':'5A','kind':'environment_verification_baselines','level':spec.LEVEL,'resolution':[1600,900],
      'seed':spec.SEED,'baselines':[{'id':j['id'],'purpose':j['purpose'],'image':str(p),'configuration':str(OUT/'configurations'/(j['id']+'.json')),'sha256':sha(p)} for j,p in zip(spec.BASELINES,paths)],
      'verification_report':str(OUT/'verification_report.json'),'contact_sheet':str(OUT/'contact_sheet.png'),'benchmark_task_count':0})
    print(json.dumps({'status':report['status'],'images':12,'protected_files':len(protected),'reflection_verified':reflection_verified},indent=2))
if __name__=='__main__':main()
