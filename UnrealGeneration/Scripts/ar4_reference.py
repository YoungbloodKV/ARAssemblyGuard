"""AR and non-AR answers from measured physical and independently measured virtual actors."""
import copy,math
import stage6cd_reference as cd
from stage6_reference import is_blocked
import complexity_reference as prior
def physical(r):
    s=copy.deepcopy(r['physical_state']);extra=s.get('extension_physical',{})
    if not r['configuration'].get('pcb_active'):extra.pop('pcb',None)
    return cd.rounded({'primary':cd.physical(s),'extension':extra})
def angle(a,b):return math.degrees(math.acos(max(-1,min(1,sum(x*y for x,y in zip(a,b))))))
def fit(v):
    rotation=max(angle(v['virtual_up'],v['physical_up']),angle(v['virtual_forward'],v['physical_forward']))
    scale=max(abs(a/b-1) for a,b in zip(v['scale'],v['physical_scale']))
    errors=[]
    if v['registration_error_cm']>5:errors.append('position')
    if rotation>5:errors.append('orientation')
    if scale>.05:errors.append('scale')
    return {'component':v['source_component'],'classification':'incorrect' if errors else 'correct','errors':errors,
            'measured_position_error_cm':v['registration_error_cm'],'measured_orientation_error_degrees':rotation,'measured_scale_error_fraction':scale}
def pcb(r):return r['physical_state']['extension_physical']['pcb']
def calculate(t,rs):
    rule=t['rule'];q=t['scope'];answer={};derivation={};uncertain=False
    virtual=[r['extra'].get('virtual_geometry',[]) for r in rs]
    if rule in ['invariance','lamp_sequence']:
        result=prior.calculate(t,rs);answer=result['reference_answer'];derivation=result['derivation']
    elif rule=='virtual_fit':
        assert all(physical(r)==physical(rs[0]) for r in rs[1:]),'Matched AR comparison changed physical equipment'
        fits=[[fit(v) for v in vs] for vs in virtual]
        answer={'views':[{'AR_present':bool(vs),'components':[{k:v[k] for k in ['component','classification','errors']} for v in vs]} for vs in fits]}
        derivation['actual_transform_tests']=fits
    elif rule=='physical_presence':
        answer={'physical_installation_by_image':[{uid:rs[i]['physical_state']['parts'][uid]['present'] for uid in q['components']} for i in range(len(rs))],
          'virtual_components_by_image':[[v['source_component'] for v in vs] for vs in virtual]}
        assert all(physical(r)==physical(rs[0]) for r in rs[1:])
    elif rule=='stale_tracking':
        uid=q['component'];pd=math.dist(rs[0]['physical_state']['parts'][uid]['position_cm'],rs[1]['physical_state']['parts'][uid]['position_cm'])
        vd=math.dist(virtual[0][0]['anchor_cm'],virtual[1][0]['anchor_cm'])
        answer={'physical_component_moved':pd>3,'virtual_component_followed':vd>3,'second_view_registered':not fit(virtual[1][0])['errors']}
        derivation={'physical_displacement_cm':pd,'virtual_displacement_cm':vd,'second_fit':fit(virtual[1][0])}
    elif rule=='exploded':
        assert physical(rs[0])==physical(rs[1]);a={x['source_actor']:x['position_cm'] for x in virtual[0][0]['nodes']};b={x['source_actor']:x['position_cm'] for x in virtual[1][0]['nodes']}
        deltas={uid:math.dist(a[uid],b[uid]) for uid in a};assert sum(d>15 for d in deltas.values())>5
        answer={'physical_assembly_changed':False,'virtual_geometry_exploded':True};derivation['measured_virtual_node_displacements_cm']=deltas
    elif rule=='virtual_depth':
        assert physical(rs[0])==physical(rs[1]);v=virtual[1][0]
        answer={'consistent_front_surface_registration':False,'incorrect_view':2}
        assert v['translation_from_physical_cm'][1]>20 and not v['depth_test_enabled']
        derivation={'actual_virtual_depth_offset_cm':v['translation_from_physical_cm'][1],'actual_depth_test_enabled':v['depth_test_enabled'],'rendered_occlusion_requires_visual_review':True}
    elif rule=='virtual_orientation':
        checks=[fit(v) for v in virtual[0]];answer={'matching_orientation':[v['component'] for v in checks if 'orientation' not in v['errors']]};derivation['actual_transform_tests']=checks
    elif rule=='connector':
        d=rs[0]['physical_state']['connection_graph'][q['cable']][q['endpoint']]
        answer={'physical_source_fully_seated':d['connected'] and d['correct_endpoint'],'virtual_reference_is_physical_installation':False};derivation['actual_connection']=d
    elif rule=='reflection_reference':
        assert physical(rs[0])==physical(rs[1]);answer={'illuminated_physical_indicators':sorted(uid for uid in rs[0]['physical_state']['lamps'] if cd.on(rs[0]['physical_state'],uid)),
          'bright_lens_color_alone_establishes_activation':False,'reflected_copies_are_extra_physical_lamps':False,'decisive_activation_evidence_image':1}
        derivation['actual_lamp_states']=[r['physical_state']['lamps'] for r in rs]
    elif rule=='defocus':
        cam=rs[0]['camera'];assert cam['dof']['depth_of_field_fstop']<1.0 and cam['dof']['depth_of_field_focal_distance']<200
        answer={'classification':'insufficient_evidence'};uncertain=True;derivation={'actual_camera':cam,'validation_requirement':'Direct image review must confirm G2 scale/needle evidence is degraded; settings alone are insufficient.'}
    elif rule=='guard_hidden':
        r=rs[0];assert r['extra']['extension_visibility']['x3_guard_pane']
        assert is_blocked(r['physical_state']['parts'][q['component']]['position_cm'],r['camera'],[r['extra']['guard_geometry']])
        assert 'MI_Panel' in r['extra']['guard_material'];answer={'classification':'insufficient_evidence'};uncertain=True
    elif rule=='pcb_faults':
        before,after=map(pcb,rs);pins=[uid for uid in after if uid.startswith('PCB_U1_pin') and not uid.endswith('_pad')]
        delta=abs((after['PCB_U1']['rotation_degrees'][1]-before['PCB_U1']['rotation_degrees'][1]+180)%360-180)
        bridge=after['PCB_bridge'];contacts=[]
        for uid in ['PCB_U1_pin3_pad','PCB_U1_pin4_pad']:
            anchor=before['PCB_U1']['position_cm'];dx=5 if 'pin3' in uid else 15
            position=after[uid]['position_cm'] if uid in after else [anchor[0]+dx,anchor[1]+17,anchor[2]-4]
            contacts.append(all(abs(a-b)<=50*scale+3 for a,b,scale in zip(bridge['position_cm'],position,bridge['scale'])))
        answer={'U1_orientation_changed':delta>5,'missing_U1_pin_count':sum(not after[uid]['present'] for uid in pins),
                'C2_present':after['PCB_C2']['present'],'bridge_between_pads_3_and_4':bridge['present'] and all(contacts)}
        derivation={'U1_yaw_delta_degrees':delta,'physical_pin_states':{uid:after[uid]['present'] for uid in pins},'bridge_contacts_fixed_pads':contacts,'pad_reference':'Captured fixed-pad actor positions when recorded; otherwise documented footprint offsets (+5/+15, +17, -4 cm) from the actual reference U1 anchor.'}
    elif rule=='pcb_presence':
        answer={'physical_IC_present_by_image':[pcb(r)[q['component']]['present'] for r in rs],
          'virtual_IC_present_by_image':[any(v['source_component']==q['component'] for v in vs) for vs in virtual]}
        assert physical(rs[0])==physical(rs[1])
    elif rule=='pcb_population':
        ids=['PCB_U'+str(n) for n in range(1,5)]+['PCB_C'+str(n) for n in range(1,5)]
        counts=[[uid for uid in ids if pcb(r)[uid]['present']] for r in rs]
        answer={'same_component_population':counts[0]==counts[1],'IC_count':sum(k.startswith('PCB_U') for k in counts[0]),'capacitor_count':sum(k.startswith('PCB_C') for k in counts[0])};derivation['actual_population']=counts
    else:raise ValueError(rule)
    return {'reference_answer':answer,'derivation':derivation,'answerability':'intentionally_insufficient_pending_review' if uncertain else 'pending_visual_review',
       'AR_presence_by_image':[bool(vs) for vs in virtual],'AR_type_by_image':['multi_component_3D_ghost_assembly' if len(vs)>1 else 'multi_mesh_3D_component_ghost' if vs else 'none' for vs in virtual],
       'reasoning_category':t['reasoning_category'],'physical_state_by_image':[physical(r) for r in rs],'virtual_state_by_image':virtual,
       'reference_method':'Independent calculations from captured physical actors, virtual mesh transforms, actual camera/light/material properties and explicit fictional rules; no evaluated AI model.',
       'potential_impact_category':'synthetic_AR_guidance_error' if t['reasoning_category'].startswith('AR_') else 'synthetic_visual_inspection_error',
       'scope':'Fictional inspection benchmark, no claim of real electrical function, mechanical torque transmission, or certified aircraft safety.'}
