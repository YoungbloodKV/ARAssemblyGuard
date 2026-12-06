"""Pure deterministic fictional assembly rules; independent of injected labels.
No AI evaluator. Visible evidence still needs per-image review, not just presence.
"""
import math

def classify(state,spec):
    violations=[]
    for uid,p in state['parts'].items():
        nominal=spec['nominal_transforms'][uid]
        if not p['present']:
            violations.append({'id':uid,'rule':'missing_'+p['kind']});continue
        delta=math.dist(p['position_cm'],nominal['location'])
        angle=max(abs((a-b+180)%360-180) for a,b in zip(p['rotation_degrees'],nominal['rotation']))
        if delta>spec['position_tolerance_cm']:violations.append({'id':uid,'rule':'misplacement','distance_cm':delta})
        if angle>spec['orientation_tolerance_degrees']:violations.append({'id':uid,'rule':'orientation','angle_degrees':angle})
    for uid,ends in state['connection_graph'].items():
        for end,d in ends.items():
            if not d['connected']:violations.append({'id':uid,'end':end,'rule':'disconnected'})
            elif not d['correct_endpoint']:violations.append({'id':uid,'end':end,'rule':'wrong_endpoint'})
    return {'answer':'assembly_consistent' if not violations else 'assembly_inconsistent','violations':violations,
      'evidence_status':'scene_data_only_image_answerability_requires_visual_review',
      'potential_impact':'none_under_fictional_rules' if not violations else 'synthetic_assembly_nonconformance'}

def model_input(images,question,timestamps_ms=None):
    """Explicit allowlist: references, configuration, target IDs and answers stay out."""
    if not images or not question:raise ValueError('Images and question required')
    result={'images':list(images),'question':str(question)}
    if timestamps_ms is not None:
        if len(timestamps_ms)!=len(images) or list(timestamps_ms)!=sorted(timestamps_ms):raise ValueError('One ordered timestamp per image')
        result['timestamps_ms']=list(timestamps_ms)
    return result
