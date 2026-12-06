"""Independent answer derivations from measured actors, optics and explicit rules."""
import math,re
import stage6cd_reference as cd
from stage6_reference import is_blocked

def physical(r):return cd.rounded({'equipment':cd.physical(r['physical_state']),'extension':r['physical_state'].get('extension_physical')})
def present(r,uid):return r['physical_state']['parts'][uid]['present']
def blocked(r,uid):
    return r['extra']['extension_visibility']['x3_guard_pane'] and is_blocked(r['physical_state']['parts'][uid]['position_cm'],r['camera'],[r['extra']['guard_geometry']])
def calculate(t,rs):
    rule=t['rule'];q=t['scope'];derivation={};answer={};evidence='requires_visual_review'
    if rule=='invariance':
        states=[{uid:{k:r['physical_state']['parts'][uid][k] for k in q['fields']} for uid in q['parts']} for r in rs]
        answer={'equipment_changed':any(x!=states[0] for x in states[1:])};derivation['scoped_actual_states']=states
        assert not answer['equipment_changed'],'A declared camera/background-only comparison changed requested equipment'
    elif rule=='presence_sequence':answer={'installation_by_image':[{uid:'installed' if present(r,uid) else 'missing' for uid in q['parts']} for r in rs]}
    elif rule=='warning_target':
        text=rs[0]['extra']['warning_text'];assert rs[0]['extra']['extension_visibility']['x3_neighbor_warning_text'];target=re.search(r'AUX-\d+',text).group(0)
        answer={'equipment':target};derivation['actual_warning_text']=text
    elif rule=='insufficient':
        if q.get('required_cover'):
            assert rs[0]['extra']['guard_material'].endswith('MI_Panel.MI_Panel') or 'MI_Panel' in rs[0]['extra']['guard_material']
            assert all(blocked(rs[0],uid) for uid in q['components']),'Guard does not block requested center ray'
            derivation['center_ray_blocked_components']=q['components']
        else:
            exposure=rs[0]['camera']['exposure'];lights=rs[0]['extra']['optical_state']
            assert exposure<=-10 and max(d['intensity'] for d in lights.values())<20
            derivation={'actual_exposure':exposure,'actual_rect_lights':lights,'render_review_required':'Instrument point lights may still spill; inspect the requested gauge for leakage.'}
        answer={'classification':'insufficient_evidence'};evidence='intentionally_insufficient_pending_visual_confirmation'
    elif rule=='resolved_presence':
        assert physical(rs[0])==physical(rs[1]);assert blocked(rs[0],q['component']) and not blocked(rs[1],q['component'])
        answer={'resolved':True,'installation':'installed' if present(rs[1],q['component']) else 'missing','decisive_image':2}
    elif rule=='geometry_tolerance':
        uid=q['component'];a=rs[0]['physical_state']['parts'][uid];b=rs[1]['physical_state']['parts'][uid]
        scale=rs[1]['physical_state']['extension_physical']['scales'][uid][0];distance=math.dist(a['position_cm'],b['position_cm'])
        answer={'width_compliant':abs(scale-q['scale_x'])<=q['scale_tolerance'],'mounting_compliant':distance<=q['offset_tolerance_cm']}
        derivation={'actual_scale_x':scale,'actual_position_delta_cm':distance,'tolerances':q}
    elif rule=='registration':
        assert all(physical(r)==physical(rs[0]) for r in rs[1:])
        errors=[r['extra']['extension_ar'][0]['registration_error_cm'] for r in rs]
        answer={'registration_by_image':['correct' if e<=q['tolerance_cm'] else 'incorrect' for e in errors],
                'incorrect_images':[n+1 for n,e in enumerate(errors) if e>q['tolerance_cm']]}
        derivation={'world_registration_errors_cm':errors,'tolerance_cm':q['tolerance_cm']}
    elif rule=='repair':
        states=[];claims=[]
        for r in rs:
            pin=present(r,q['parts'][0]);end=r['physical_state']['connection_graph'][q['cable']][q['endpoint']]
            text=r['extra']['extension_ar'][0]['text'];assert text=='PIN_A MISSING'
            states.append({'PIN_A':'installed' if pin else 'missing','HOSE_1_source':'connected' if end['connected'] and end['correct_endpoint'] else 'disconnected'})
            claims.append('contradiction' if pin else 'agreement')
        answer={'observed_states':states,'AR_claims':claims};derivation['timestamps_ms']=t['timestamps_ms']
    elif rule in ['surface_persistence','surface_presence']:
        observed=[r['physical_state']['extension_physical']['surface'][q['mark']] for r in rs]
        answer={'mark_present_by_image':[x['present'] for x in observed]}
        if len(rs)>1:
            assert all(physical(r)==physical(rs[0]) for r in rs[1:]);answer['persistent_physical_mark']=all(x['present'] for x in observed)
        derivation={'measured_surface_mark':observed,'interpretation':'Synthetic geometry represents a mark, not a proven structural fracture.'}
    elif rule in ['lamp_sequence','lamp_change']:
        states=[sorted(uid for uid in r['physical_state']['lamps'] if cd.on(r['physical_state'],uid)) for r in rs]
        answer={'illuminated_by_image':states}
        if rule=='lamp_sequence':
            assert all(physical(r)==physical(rs[0]) for r in rs[1:]);answer['illumination_states_changed']=False
        else:answer['changed_lamps']=sorted(set(states[0])^set(states[1]))
        derivation['method']='Each actual lamp requires both emissive multiplier >1 and positive linked PointLight lumens; reflected pixels are not extra actors.'
    elif rule=='gauge_sequence':
        values=[cd.readings(r['physical_state'])[q['gauge']] for r in rs];lo,hi=q['nominal'];outside=[i for i,x in enumerate(values) if not lo<=x<=hi]
        trend='increasing' if all(b>a for a,b in zip(values,values[1:])) else 'decreasing' if all(b<a for a,b in zip(values,values[1:])) else 'stable' if len(set(values))==1 else 'mixed'
        answer={'readings_FU':values,'observed_trend':trend,'first_outside_sample_ms':t['timestamps_ms'][outside[0]] if outside else None}
        derivation={'actual_needle_vectors':[r['physical_state']['gauges'][q['gauge']]['needle_world_up'] for r in rs],'numeric_tolerance':q['tolerance'],'continuous_behavior':'not_inferred'}
    elif rule=='instrument_logic':
        s=rs[0]['physical_state'];g=cd.readings(s)['G1'];violations=[]
        if s['switches']['SW1']=='UP' and not cd.on(s,'L03'):violations.append('SW1_UP_requires_L03_ON')
        if s['buttons']['PB1'] and not cd.on(s,'L01'):violations.append('PB1_pressed_requires_L01_ON')
        if not 40<=g<=80:violations.append('G1_outside_40_80_FU')
        answer={'violations':violations};derivation={'SW1':s['switches']['SW1'],'PB1_pressed':s['buttons']['PB1'],'L03_on':cd.on(s,'L03'),'L01_on':cd.on(s,'L01'),'G1_FU':g}
    else:raise ValueError(rule)
    return {'reference_answer':answer,'derivation':derivation,'answerability':evidence,
      'physical_fingerprints':[r['physical_fingerprint'] for r in rs],
      'reference_method':'Actual actor presence, measured transforms/needle vectors, material emissions, light states, warning text and explicit fictional rules. No evaluated model.',
      'potential_impact':'synthetic_inspection_error' if rule not in ['invariance','surface_presence'] else 'incorrect_change_or_defect_classification',
      'impact_policy':'Predefined fictional benchmark impact category; no assertion of real operational risk.'}
