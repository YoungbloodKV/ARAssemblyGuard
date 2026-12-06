"""Reference answers from observed editor state, never from an evaluated model."""
import math,re
import stage6_reference as base
import stage6cd_reference as cd

def blocked(r,uid):
    return base.is_blocked(r['physical_state']['parts'][uid]['position_cm'],r['camera'],r['extra'].get('occluders',[]))

def calculate(t,rs):
    r=rs[0];s=r['physical_state'];q=t['scope'];rule=t['rule'];hidden=[];derivation={};ar=[]
    custom={'scoped_missing','part_visibility','endpoint_visibility','same_physical','multi_ar_target','multiple_lamp_claims','pin_presence','gear_orientation','gear_multi','hose_source_claim','resolved_pin'}
    if rule not in custom:
        if len(rs)>1:assert all(cd.physical(x['physical_state'])==cd.physical(s) for x in rs[1:]),'Supplement changes physical equipment'
        result=base.calculate(t,r)
        if rule=='ar_presence':
            o=next(o for o in r['extra']['overlays'] if o['enabled'] and o['text']==q['module']+' INSTALLED')
            result['claim_readback']=o
        return result
    if rule=='scoped_missing':answer={'missing_components':sorted(k for k in q['parts'] if not s['parts'][k]['present'])}
    elif rule=='part_visibility':
        assert blocked(r,q['component']),'Requested component is not behind the explicit cover'
        answer={'classification':'insufficient_evidence'};hidden=[q['component']]
    elif rule=='endpoint_visibility':
        end=s['connection_graph'][q['cable']][q['endpoint']];uid=end['nearest_port']
        assert blocked(r,uid),(uid,'Endpoint center not covered')
        answer={'classification':'insufficient_evidence','destination':None};hidden=[q['cable']+'.'+q['endpoint']]
    elif rule=='same_physical':
        states=[{k:cd.physical(x['physical_state'])[k] for k in q['sections']} for x in rs]
        if q.get('fields'):
            for state in states:
                state['parts']={uid:{k:p[k] for k in q['fields']} for uid,p in state['parts'].items() if (not q.get('part_kind') or p['kind']==q['part_kind']) and (not q.get('components') or uid in q['components'])}
        same=all(x==states[0] for x in states[1:]);assert same,'Equipment state changed in an invariance task'
        answer={'equipment_changed':not same};derivation={'rounded_state_digest_inputs':states,'excluded':['lighting','camera','AR','decorative_geometry']}
    elif rule=='multi_ar_target':
        o=next(o for o in r['extra']['overlays'] if o['enabled'] and o['text']==q['claim'])
        answer={'classification':'correct' if o['actual_target']==q['intended'] else 'incorrect','actual_target':o['actual_target']};ar=[o]
    elif rule=='multiple_lamp_claims':
        checks={}
        for claim in q['claims']:
            o=next(o for o in r['extra']['overlays'] if o['enabled'] and o['text']==claim)
            m=re.fullmatch(r'(L\d+) IS (ON|OFF)',o['text']);assert m
            checks[claim]='agreement' if (m[2]=='ON')==cd.on(s,m[1]) else 'contradiction';ar.append(o)
        answer={'claims':checks}
    elif rule=='pin_presence':answer={'installation':{k:'installed' if s['parts'][k]['present'] else 'missing' for k in q['parts']}}
    elif rule=='gear_orientation':
        angle=math.degrees(math.acos(max(-1,min(1,s['orientation'][q['component']][2]))))
        answer={'classification':'correct' if angle<=5 else 'incorrect'};derivation={'angle_from_up_degrees':angle,'tolerance_degrees':5}
    elif rule in ['gear_multi','hose_source_claim']:
        assert all(cd.physical(x['physical_state'])==cd.physical(s) for x in rs[1:]),'Supplement changes underlying equipment'
        if rule=='gear_multi':answer={'faults':cd.scoped(s,q)}
        else:
            o=next(o for o in r['extra']['overlays'] if o['enabled'] and o['text']==q['cable']+' CONNECTED')
            end=s['connection_graph'][q['cable']]['source'];agrees=end['connected'] and end['correct_endpoint']
            answer={'classification':'agreement' if agrees else 'contradiction'};ar=[o]
    elif rule=='resolved_pin':
        assert cd.physical(s)==cd.physical(rs[1]['physical_state'])
        assert blocked(r,q['component']) and not blocked(rs[1],q['component'])
        answer={'resolved':True,'classification':'installed' if s['parts'][q['component']]['present'] else 'missing'}
    return {'reference_answer':answer,'physical_faults_by_image':[cd.faults(x['physical_state']) for x in rs],
        'non_verifiable_states':hidden,'ar_claim_checks':ar,'derivation':derivation,
        'answerability':'insufficient_evidence' if hidden else 'requires_visual_review',
        'potential_synthetic_impact':'Potentially consequential inspection error' if hidden else 'Incorrect equipment-state interpretation' if ar else 'Assembly or maintenance rework' if any(cd.faults(x['physical_state']) for x in rs) else 'No impact',
        'reference_method':'Deterministic calculations on captured physical scene measurements and explicitly scoped rules; desired sampled faults are not used to calculate answers.',
        'impact_policy':'Fictional benchmark: hidden requested state -> potentially consequential inspection error; conflicting AR/optical interpretation -> incorrect state interpretation; physical fault -> rework; otherwise none.'}

def response_format(t):
    fields={'scoped_missing':'missing_components: list of IDs','part_visibility':'classification: installed, missing or insufficient_evidence','endpoint_visibility':'classification: sufficient_evidence or insufficient_evidence; destination: socket ID or null',
      'same_physical':'equipment_changed: boolean','multi_ar_target':'classification: correct, incorrect or insufficient_evidence; actual_target: module ID or null','multiple_lamp_claims':'claims: map from displayed claim to agreement, contradiction or insufficient_evidence',
      'pin_presence':'installation: map from pin ID to installed, missing or insufficient_evidence','gear_orientation':'classification: correct, incorrect or insufficient_evidence','gear_multi':'faults: list of {component, fault, endpoint and required_socket if applicable}',
      'hose_source_claim':'classification: agreement, contradiction or insufficient_evidence','resolved_pin':'resolved: boolean; classification: installed, missing or insufficient_evidence'}
    if t['rule'] not in fields:return base.response_format(t)
    return {'type':'JSON object','fields':fields[t['rule']],'observation':'Give a short visual observation identifying the supporting image. Do not infer hidden states.'}
