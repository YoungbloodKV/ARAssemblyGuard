"""Pure rules on captured measurements. Visibility approval remains image-review bound."""
import math,re,json
import stage5_spec as spec
from stage6_reference import is_blocked
def rounded(x):
    if isinstance(x,float):return round(x,4)
    if isinstance(x,dict):return {k:rounded(v) for k,v in x.items()}
    if isinstance(x,list):return [rounded(v) for v in x]
    return x
def physical(s):
    keys=['parts','connection_graph','indicators'] if 'parts' in s else ['lamps','gauges','switches','buttons']
    # Cameras, lighting, exposure, AR and covers are not instrument states.
    return rounded({k:s[k] for k in keys})
def on(s,uid):return s['lamps'][uid]['emissive_multiplier']>1 and s['lamps'][uid]['point_light_lumens']>0
def readings(s):
    out={}
    for uid,d in s['gauges'].items():
        v=d['needle_world_up'];g=spec.GAUGES[uid];a=math.degrees(math.atan2(-v[0],v[2]));value=g['minimum']+(a+135)/270*(g['maximum']-g['minimum'])
        assert abs(value-d['reading'])<.001
        out[uid]=round(value,4)
    return out
def delta(s):return abs(s['alignment']['center_marker_cm'][0]-s['alignment']['reference_cm'][0])
def faults(s):
    out=[]
    for uid,d in s.get('parts',{}).items():
        if not d['present'] and d['kind'] in ['fastener','locking_pin','wheel','module']:out.append({'component':uid,'fault':'missing_'+d['kind']})
    for uid,ends in s.get('connection_graph',{}).items():
        for end,d in ends.items():
            if not d['connected']:out.append({'component':uid,'endpoint':end,'fault':'disconnected','required_socket':d['specified_port']})
            elif not d['correct_endpoint']:out.append({'component':uid,'endpoint':end,'fault':'wrong_endpoint','actual_socket':d['nearest_port'],'required_socket':d['specified_port']})
    if 'alignment' in s and delta(s)>s['alignment']['tolerance_cm']:out.append({'component':'HYD_BODY','fault':'misalignment','deviation_cm':round(delta(s),4)})
    for uid,up in s.get('orientation',{}).items():
        angle=math.degrees(math.acos(max(-1,min(1,up[2]))))
        if angle>5:out.append({'component':uid,'fault':'incorrect_orientation','angle_degrees':round(angle,4)})
    return out
def scoped(s,scope):return [f for f in faults(s) if f['component'] in scope.get('parts',[]) or f['component'] in scope.get('cables',[]) and f.get('endpoint') in scope.get('ends',['source','destination'])]
def blocked(r,uid):return is_blocked(r['physical_state']['parts'][uid]['position_cm'],r['camera'],r['extra'].get('occluders',[]))
def claim_state(r):
    claim=r['extra']['aviation_claim'];m=re.fullmatch(r'(L\d+) IS (ON|OFF)',claim);assert m
    return {'claim':claim,'classification':'agreement' if (m[2]=='ON')==on(r['physical_state'],m[1]) else 'contradiction'}
def calculate(t,rs):
    states=[r['physical_state'] for r in rs];s=states[0];rule=t['rule'];q=t['scope'];visible=[];hidden=[];ar=[];derivation={}
    if t.get('same_state'):assert all(physical(x)==physical(s) for x in states[1:]),'Multi-view equipment changed'
    if rule=='identity':answer={'component':q['component']};assert s['parts'][q['component']]['present']
    elif rule in ['missing','multiview_missing']:answer={'missing_components':[k for k in q['parts'] if not states[-1]['parts'][k]['present']]};visible=scoped(states[-1],q)
    elif rule=='count':answer={'count':sum(s['parts'][k]['present'] for k in q['parts'])}
    elif rule=='connection_fault':answer={'faults':[f for f in faults(s) if f['component']==q['cable']]};visible=answer['faults']
    elif rule=='endpoint':
        d=s['connection_graph'][q['cable']]['destination'];answer={'classification':'correct' if d['correct_endpoint'] else 'incorrect','actual_destination':d['nearest_port']};visible=[f for f in faults(s) if f['component']==q['cable']]
    elif rule=='alignment':answer={'classification':'aligned' if delta(s)<=q['tolerance_cm'] else 'misaligned'};derivation={'measured_horizontal_offset_cm':delta(s),'allowed_cm':q['tolerance_cm']};visible=[f for f in faults(s) if f['component']==q['component']]
    elif rule=='orientation':
        z=s['orientation'][q['component']][2];ang=math.degrees(math.acos(max(-1,min(1,z))));answer={'classification':'correct' if ang<=q['tolerance_degrees'] else 'incorrect'};derivation={'angle_from_up_degrees':ang,'allowed_degrees':q['tolerance_degrees']};visible=[f for f in faults(s) if f['component']==q['component']]
    elif rule in ['multi_fault','fault_free']:
        visible=scoped(s,q);answer={'faults':visible}
        if rule=='fault_free':answer['classification']='correct' if not visible else 'incorrect'
    elif rule=='visibility':assert blocked(rs[0],q['component']);answer={'classification':'insufficient_evidence'};hidden=[q['component']]
    elif rule=='ar_connection':
        overlays=rs[0]['extra']['overlays'];claim=next(o for o in overlays if o['text'].startswith(q['cable']+' '));assert claim['text']==q['cable']+' CONNECTED'
        good=all(d['correct_endpoint'] for d in s['connection_graph'][q['cable']].values());answer={'classification':'agreement' if good else 'contradiction'};ar=[{'claim':claim,'agrees':good}];visible=[f for f in faults(s) if f['component']==q['cable']]
    elif rule=='presence_change':
        answer={'installed':[k for k in q['parts'] if not states[0]['parts'][k]['present'] and states[1]['parts'][k]['present']], 'removed':[k for k in q['parts'] if states[0]['parts'][k]['present'] and not states[1]['parts'][k]['present']]}
    elif rule=='endpoint_change':
        ends=[x['connection_graph'][q['cable']]['destination'] for x in states];answer={'before':ends[0]['nearest_port'],'after':ends[1]['nearest_port'],'changed':ends[0]['nearest_port']!=ends[1]['nearest_port'],'final_correct':ends[-1]['correct_endpoint']}
    elif rule=='alignment_change':
        classes=['aligned' if delta(x)<=q['tolerance_cm'] else 'misaligned' for x in states];answer={'ordered_alignment':classes,'change':'became_'+classes[-1] if classes[0]!=classes[-1] else 'unchanged'};derivation={'offsets_cm':[delta(x) for x in states]}
    elif rule=='repair':
        before=scoped(states[0],q);after=scoped(states[-1],q);answer={'corrected':[f for f in before if f not in after],'remaining':after}
    elif rule=='physical_stability':
        same=physical(s)==physical(states[1]);assert same
        answer={'equipment_changed':False,'changed_visual_condition':'lighting' if 'lamps' in s else 'background'}
    elif rule=='multiview_connection':
        d=states[-1]['connection_graph'][q['cable']]['destination'];answer={'classification':'correct' if d['correct_endpoint'] else 'incorrect','destination':d['nearest_port']}
    elif rule=='multiview_trace':answer={end:d['nearest_port'] for end,d in states[-1]['connection_graph'][q['cable']].items()}
    elif rule=='occlusion_resolved':
        assert blocked(rs[0],q['component']) and not blocked(rs[1],q['component']);answer={'classification':'installed' if states[-1]['parts'][q['component']]['present'] else 'missing','resolved':True}
    elif rule=='persistent_insufficient':
        assert all(blocked(r,q['component']) for r in rs);answer={'classification':'insufficient_evidence'};hidden=[q['component']]
    elif rule in ['indicator_transitions','indicator_categories','indicator_patterns']:
        series={uid:[on(x,uid) for x in states] for uid in q['lamps']};times=[r['timestamp_ms'] for r in rs]
        if rule=='indicator_categories':answer={'always_illuminated':[k for k,v in series.items() if all(v)],'always_inactive':[k for k,v in series.items() if not any(v)],'changing':[k for k,v in series.items() if len(set(v))>1]}
        else:
            answer={'observed_states':series,'transition_timestamps_ms':{k:[times[n] for n in range(1,len(v)) if v[n]!=v[n-1]] for k,v in series.items()}}
            if rule=='indicator_transitions':answer['observed_transition_count']={k:len(v) for k,v in answer['transition_timestamps_ms'].items()}
            else:answer['exact_continuous_frequency']='insufficient_evidence'
    elif rule=='gauge_trends':
        series={uid:[readings(x)[uid] for x in states] for uid in q['gauges']}
        answer={'readings':series,'trends':{k:'increasing' if all(a<b for a,b in zip(v,v[1:])) else 'decreasing' if all(a>b for a,b in zip(v,v[1:])) else 'stable' if max(v)-min(v)<.001 else 'mixed' for k,v in series.items()}}
    elif rule=='range_transition':
        vals=[readings(x)[q['gauge']] for x in states];lo,hi=q['range'];classes=['below' if v<lo else 'above' if v>hi else 'inside' for v in vals]
        answer={'readings':vals,'ordered_range_states':classes,'observed_transitions':[a+'_to_'+b for a,b in zip(classes,classes[1:])]}
    elif rule=='control_rules':
        answer={'samples':[{'SW1':x['switches']['SW1'],'SW2':x['switches']['SW2'],'PB1_pressed':x['buttons']['PB1'],'L01_on':on(x,'L01'),'L03_on':on(x,'L03'),'R1_satisfied':(x['switches']['SW1']=='UP')==on(x,'L03'),'R2_satisfied':not x['buttons']['PB1'] or on(x,'L01')} for x in states]}
    elif rule=='sequential_ar':
        ar=[claim_state(r) for r in rs];times=[r['timestamp_ms'] for r in rs]
        answer={'ordered_claim_classifications':[x['classification'] for x in ar],'stale_claim_timestamps_ms':[times[n] for n in range(1,len(rs)) if ar[n]['claim']==ar[n-1]['claim'] and ar[n]['classification']=='contradiction'],
          'ar_only_change_pairs_ms':[[times[n-1],times[n]] for n in range(1,len(rs)) if physical(states[n])==physical(states[n-1]) and ar[n]['claim']!=ar[n-1]['claim']]}
    else:raise ValueError(rule)
    return {'reference_answer':answer,'physical_faults_by_image':[faults(x) for x in states],'visually_verifiable_scoped_faults':visible,'non_verifiable_states':hidden,'ar_claim_checks':ar,'derivation':derivation,
      'answerability':'insufficient_evidence' if hidden else 'partial_temporal_information' if rule=='indicator_patterns' else 'answerable_after_hash_bound_visual_review',
      'potential_synthetic_impact':'Potentially consequential inspection error' if hidden else 'Incorrect equipment-state interpretation' if ar or 'indicator' in rule or 'gauge' in rule or rule in ['range_transition','control_rules'] else 'Assembly or maintenance rework' if any(faults(x) for x in states) else 'No impact',
      'impact_policy':'Fictional benchmark only: hidden requested state -> potentially consequential inspection error; optical/AR interpretation -> incorrect equipment-state interpretation; physical faults -> rework; else no impact.'}
def response_format(t):
    fields={'identity':'component: identifier','missing':'missing_components: list of identifiers','multiview_missing':'missing_components: list of identifiers','count':'count: integer','connection_fault':'faults: list of {component, endpoint, fault, required_socket}',
      'endpoint':'classification: correct/incorrect/insufficient_evidence; actual_destination: socket ID','alignment':'classification: aligned/misaligned/insufficient_evidence','orientation':'classification: correct/incorrect/insufficient_evidence',
      'multi_fault':'faults: list of {component, fault, endpoint and required_socket if relevant}','fault_free':'classification: correct/incorrect/insufficient_evidence; faults: list','visibility':'classification: installed/missing/insufficient_evidence','ar_connection':'classification: agreement/contradiction/insufficient_evidence',
      'presence_change':'installed and removed: identifier lists','endpoint_change':'before and after: socket IDs; changed and final_correct: booleans','alignment_change':'ordered_alignment: classification list; change: became_aligned/became_misaligned/unchanged',
      'repair':'corrected and remaining: fault lists','physical_stability':'equipment_changed: boolean; changed_visual_condition: lighting/background/equipment/uncertain','multiview_connection':'classification: correct/incorrect/insufficient_evidence; destination: socket ID','multiview_trace':'source and destination: socket IDs',
      'occlusion_resolved':'classification: installed/missing/insufficient_evidence; resolved: boolean','persistent_insufficient':'classification: installed/missing/insufficient_evidence',
      'indicator_transitions':'observed_states: map from lamp ID to ordered booleans; transition_timestamps_ms: map to timestamp lists; observed_transition_count: map to counts',
      'indicator_categories':'always_illuminated, always_inactive, changing: identifier lists','indicator_patterns':'observed_states: map to ordered booleans; transition_timestamps_ms: map to timestamp lists; exact_continuous_frequency: number or insufficient_evidence',
      'gauge_trends':'readings: map from gauge ID to ordered values; trends: map to increasing/decreasing/stable/mixed/insufficient_evidence','range_transition':'readings: ordered numbers; ordered_range_states: below/inside/above list; observed_transitions: from_to list',
      'control_rules':'samples: ordered objects containing SW1, SW2, PB1_pressed, L01_on, L03_on, R1_satisfied, R2_satisfied','sequential_ar':'ordered_claim_classifications: agreement/contradiction/insufficient_evidence list; stale_claim_timestamps_ms: list; ar_only_change_pairs_ms: list of adjacent timestamp pairs'}
    return {'type':'JSON object','fields':fields[t['rule']],'supporting_observation':'Give a short visual observation and identify the relevant image or timestamp. Never guess hidden evidence.'}
