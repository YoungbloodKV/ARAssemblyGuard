"""Additive diagnostics. Original scores, predictions and strict matching stay intact."""
from Backend.scoring import score,same,fault_metrics
from Backend.audit_results import normalize_prediction

# Deliberately narrow, documented aliases observed in the pilot. No fuzzy/AI equivalence.
FAULT_ALIASES={'missing from required site':'missing_locking_pin','missing top-bracket fastener head':'missing_fastener'}
def canonical_fault(f):
    f=dict(f);f['fault']=FAULT_ALIASES.get(f.get('fault'),f.get('fault'))
    if f.get('fault') in ['missing_locking_pin','missing_fastener']:return {k:f[k] for k in ['component','fault'] if k in f}
    return f

def diagnose(reference,prediction):
    normalized,changed=normalize_prediction(prediction)
    strict=score(reference,prediction);normal=score(reference,normalized)
    out={'scoring_version':'studio-additive-1','strict':strict,'normalized':normal,'format_normalized':changed,
      'classification':'passed' if strict['correct'] else 'format_mismatch' if normal['correct'] else 'answer_mismatch_requires_review',
      'review_note':'Automatic mismatch classification does not diagnose visual perception or image answerability.'}
    if isinstance(reference.get('faults'),list) and isinstance(normalized.get('faults'),list):
        if all(isinstance(f,dict) for f in reference['faults']+normalized['faults']):
            out['canonical_fault_metrics']=fault_metrics([canonical_fault(f) for f in reference['faults']],[canonical_fault(f) for f in normalized['faults']])
            out['fault_alias_policy']={'aliases':FAULT_ALIASES,'identifier_aliases':{},'ignorable_fields':'endpoint/required_socket only for non-connection missing pin/fastener faults','affects_strict_or_normalized':False}
    temporal={}
    for key,expected in reference.items():
        actual=normalized.get(key)
        if key.startswith('ordered_') and isinstance(expected,list):
            flags=[same(v,actual[n]) if isinstance(actual,list) and n<len(actual) else False for n,v in enumerate(expected)]
            temporal[key]={'ordered_exact':same(expected,actual),'frame_accuracy':sum(flags)/len(flags) if flags else None,'frame_results':flags,
                'unexpected_frames':max(0,len(actual)-len(expected)) if isinstance(actual,list) else 0}
        if ('pairs_ms' in key or 'timestamps_ms' in key) and isinstance(expected,list):
            temporal[key]=fault_metrics(expected,actual if isinstance(actual,list) else [])
    if temporal:out['temporal_metrics']=temporal
    return out
