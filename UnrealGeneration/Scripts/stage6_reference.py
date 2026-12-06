"""Independent calculations on measured scene data; no evaluated-model predictions."""
import math,re
import stage5_spec as spec

def is_blocked(point,camera,blocks):
    origin=camera.get('location');
    if not origin:return False
    direction=[p-o for p,o in zip(point,origin)]
    for b in blocks:
        lo,hi=0.,1.
        for axis in range(3):
            half=b['scale'][axis]*50;lower=b['location'][axis]-half;upper=b['location'][axis]+half
            if abs(direction[axis])<1e-8:
                if not lower<=origin[axis]<=upper:lo,hi=1,0;break
            else:
                a=(lower-origin[axis])/direction[axis];z=(upper-origin[axis])/direction[axis]
                lo=max(lo,min(a,z));hi=min(hi,max(a,z))
        if lo<=hi and 0<lo<1:return True
    return False

def calculate(t,r):
    s=r['physical_state'];rule=t['rule'];scope=t['scope'];extra=r.get('extra',{});physical=[];ar_errors=[]
    if t['environment']=='aviation':
        active=lambda ids:sorted(k for k in ids if s['lamps'][k]['emissive_multiplier']>1 and s['lamps'][k]['point_light_lumens']>0)
        if rule=='lamps':answer={'illuminated':active(scope['lamps'])}
        elif rule=='lamp_partition':
            on=active(scope['lamps']);answer={'illuminated':on,'inactive':sorted(set(scope['lamps'])-set(on))}
        elif rule=='lamp_count':answer={'count':len(active(scope['lamps']))}
        elif rule=='reflection':answer={'lower_console_lights':'reflections','illuminated_physical_lamps':active(scope['lamps'])}
        elif rule=='visibility':
            g=scope['gauge'];p=spec.GAUGES[g]['position'];assert is_blocked(p,r['camera'],extra.get('occluders',[]))
            answer={'classification':'insufficient_evidence','reading':None}
        elif rule in ['gauge','gauge_range']:
            uid=scope['gauge'];g=spec.GAUGES[uid];v=s['gauges'][uid]['needle_world_up'];ang=math.degrees(math.atan2(-v[0],v[2]))
            val=g['minimum']+(ang+135.)/270.*(g['maximum']-g['minimum']);assert abs(val-s['gauges'][uid]['reading'])<.001
            answer={'gauge':uid,'reading':round(val,5),'units':g['units']}
            if rule=='gauge_range':answer['within_range']=g['nominal'][0]<=val<=g['nominal'][1]
        elif rule=='switches':answer={'positions':s['switches']}
        elif rule=='buttons':answer={'pressed':sorted(k for k,v in s['buttons'].items() if v),'released':sorted(k for k,v in s['buttons'].items() if not v)}
        elif rule=='logic':
            satisfied={'R1':(s['switches']['SW1']=='UP')==('L03' in active(['L03'])),'R2':not s['buttons']['PB1'] or 'L01' in active(['L01'])}
            answer={'rules_satisfied':satisfied,'all_satisfied':all(satisfied.values())}
        elif rule=='ar_lamp':
            claim=extra['aviation_claim'];uid=scope['lamp'];match=re.fullmatch(r'(L\d+) IS (ON|OFF)',claim);assert match and match[1]==uid
            agrees=(match[2]=='ON')==(uid in active([uid]));answer={'classification':'agreement' if agrees else 'contradiction'}
            if not agrees:ar_errors=[{'target':uid,'fault':'illumination_claim_contradiction','claim':claim}]
        else:raise ValueError(rule)
        for claim in [extra.get('aviation_claim'),extra.get('additional_aviation_claim')]:
            match=re.fullmatch(r'(L\d+) IS (ON|OFF)',claim or '')
            if match and ((match[2]=='ON')!=(match[1] in active([match[1]]))):
                err={'target':match[1],'fault':'illumination_claim_contradiction','claim':claim}
                if err not in ar_errors:ar_errors.append(err)
    else:
        parts=s['parts'];mods={k:v for k,v in parts.items() if v['kind']=='module'}
        slots=s.get('slots') or {('R1' if k[0]=='A' else 'R2')+'-S'+k[1:]:{'required_module':k,'position':v['position_cm'],'rack':'R1' if k[0]=='A' else 'R2'} for k,v in mods.items()}
        occupancy={slot:[k for k,v in mods.items() if v['present'] and math.dist(v['position_cm'],d['position'])<=3] for slot,d in slots.items()}
        graph=s['connection_graph']
        for k,v in mods.items():
            if not v['present']:physical.append({'component':k,'fault':'missing_module'});continue
            slot=next(slot for slot,d in slots.items() if d['required_module']==k)
            if k not in occupancy[slot]:physical.append({'component':k,'fault':'incorrect_slot','actual_slot':next((p for p,names in occupancy.items() if k in names),None)})
            if 'orientation_markers' in s and s['orientation_markers'][k][2]<math.cos(math.radians(5)):
                physical.append({'component':k,'fault':'incorrect_orientation'})
        for k,v in parts.items():
            if v['kind']=='fastener' and not v['present']:
                parent=k.rsplit('_F',1)[0]
                if parent not in mods or mods[parent]['present']:physical.append({'component':k,'fault':'missing_fastener'})
        for k,ends in graph.items():
            for end,d in ends.items():
                if not d['connected']:physical.append({'component':k,'endpoint':end,'fault':'disconnected'})
                elif not d['correct_endpoint']:physical.append({'component':k,'endpoint':end,'fault':'wrong_endpoint','actual_port':d['nearest_port'],'required_port':d['specified_port']})
        if rule=='slot_identity':answer={'module':occupancy[scope['slots'][0]][0] if occupancy[scope['slots'][0]] else None}
        elif rule=='module_count':answer={'count':sum(len(names) for slot,names in occupancy.items() if slots[slot]['rack']==scope['rack'])}
        elif rule=='trace':answer={'source':graph[scope['cable']]['source']['nearest_port'],'destination':graph[scope['cable']]['destination']['nearest_port']}
        elif rule=='connection':
            d=graph[scope['cable']]['destination'];answer={'classification':'correct' if d['correct_endpoint'] else 'incorrect','actual_destination':d['nearest_port']}
        elif rule=='connection_faults':answer={'faults':[f for f in physical if f['component'] in scope['cables']]}
        elif rule=='fasteners':answer={'missing_fasteners':[f['component'] for f in physical if f['fault']=='missing_fastener' and f['component'].rsplit('_F',1)[0] in scope['modules']]}
        elif rule=='missing_modules':answer={'missing_modules':[f['component'] for f in physical if f['fault']=='missing_module']}
        elif rule=='orientation':answer={'incorrectly_oriented':[f['component'] for f in physical if f['fault']=='incorrect_orientation' and f['component'] in scope['modules']]}
        elif rule=='slot_assignment':answer={'actual_slots':{k:next((slot for slot,names in occupancy.items() if k in names),None) for k in scope['modules']}}
        elif rule=='multi_fault':answer={'faults':[f for f in physical if (f['component'] in scope['modules'] and f['fault']=='incorrect_orientation') or
          (f['fault']=='missing_fastener' and f['component'].rsplit('_F',1)[0] in scope['modules']) or
          (f['component'] in scope['cables'] and f.get('endpoint') in scope['ends'])]}
        elif rule=='presence_visibility':
            statuses={}
            for slot in scope['slots']:
                blocked=is_blocked(slots[slot]['position'],r['camera'],extra.get('occluders',[]))
                statuses[slot]='not_verifiable' if blocked else ('installed' if occupancy[slot] else 'missing')
            answer={'slot_states':statuses}
        elif rule=='ar_target':
            o=extra['overlays'][0];answer={'classification':'correct' if o['measured_target']==scope['module'] else 'incorrect','actual_target':o['measured_target']}
            if answer['classification']=='incorrect':ar_errors=[{'fault':'wrong_ar_target','intended':scope['module'],'actual':o['measured_target']}]
        elif rule=='ar_presence':
            present=mods[scope['module']]['present'];answer={'classification':'agreement' if present else 'contradiction'}
            if not present:ar_errors=[{'fault':'presence_claim_contradiction','component':scope['module']}]
        elif rule=='fault_free':
            faults=[f for f in physical if f['fault']=='missing_module' and f['component'] in scope['modules'] or f['fault']=='missing_fastener' and f['component'].rsplit('_F',1)[0] in scope['modules']]
            answer={'classification':'correct' if not faults else 'incorrect','faults':faults}
        elif rule=='connection_visibility':
            hidden=[]
            for uid in scope['cables']:
                pos=parts[graph[uid]['destination']['nearest_port']]['position_cm']
                assert is_blocked(pos,r['camera'],extra.get('occluders',[])),(uid,pos)
                hidden.append(uid)
            answer={'not_verifiable':hidden}
        else:raise ValueError(rule)
    insufficient=rule in ['visibility','presence_visibility','connection_visibility']
    impact='None'
    if insufficient:impact='Potentially consequential inspection error'
    elif ar_errors or rule in ['logic','gauge_range']:impact='Incorrect equipment-state interpretation'
    elif physical:impact='Assembly or maintenance rework'
    return {'reference_answer':answer,'physical_faults':physical,'ar_errors':ar_errors,
      'answerability':'insufficient_evidence_for_requested_state' if insufficient else 'requires_visual_review',
      'synthetic_impact':impact,'reference_method':'Independent deterministic rules applied to measured Unreal geometry, illumination and source capture records.',
      'impact_rule':'Insufficient evidence -> potentially consequential inspection error; conflicting AR/operating interpretation -> incorrect equipment-state interpretation; physical faults -> assembly or maintenance rework; otherwise none.'}

def response_format(t):
    kinds={'lamps':'illuminated: list of lamp IDs','lamp_partition':'illuminated and inactive: lists of IDs','lamp_count':'count: integer',
      'reflection':'lower_console_lights: reflections or physical_sources; illuminated_physical_lamps: ID list',
      'visibility':'classification: sufficient_evidence or insufficient_evidence; reading: number or null',
      'gauge':'gauge: ID; reading: number; units: string','gauge_range':'gauge: ID; reading: number; units: string; within_range: boolean',
      'switches':'positions: map from switch ID to UP or DOWN','buttons':'pressed and released: lists of button IDs',
      'logic':'rules_satisfied: map from rule ID to boolean; all_satisfied: boolean','ar_lamp':'classification: agreement, contradiction or insufficient_evidence',
      'slot_identity':'module: ID or null','module_count':'count: integer','trace':'source and destination: socket IDs',
      'connection':'classification: correct, incorrect or insufficient_evidence; actual_destination: socket ID or null',
      'connection_faults':'faults: list of {component, endpoint, fault}','fasteners':'missing_fasteners: list of module_F-number IDs',
      'missing_modules':'missing_modules: list of IDs','orientation':'incorrectly_oriented: list of IDs','slot_assignment':'actual_slots: map from module ID to slot ID',
      'multi_fault':'faults: list of {component, fault, endpoint if applicable}','presence_visibility':'slot_states: map from slot ID to installed, missing or not_verifiable',
      'ar_target':'classification: correct, incorrect or insufficient_evidence; actual_target: module ID or null',
      'ar_presence':'classification: agreement, contradiction or insufficient_evidence','fault_free':'classification: correct, incorrect or insufficient_evidence; faults: list',
      'connection_visibility':'not_verifiable: list of cable IDs'}
    return {'type':'JSON object','fields':kinds[t['rule']],'observations':'One short supporting visual observation; do not guess hidden information.'}
