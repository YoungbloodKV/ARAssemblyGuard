"""Neutral short labels from public task scope, never reference answers."""
TITLES = {
 'target':'AR inspection target', 'equipment':'Equipment identity and AR', 'spatial':'Housing and base relationships',
 'bolts':'Mounting bolt count', 'supports':'Support-post count', 'cable_id':'Cable-section identification', 'connectors':'Socket and plug count',
 'power':'Power display and AR claim', 'health':'Health display and AR claim', 'read_power':'Power-display readability',
 'warning_association':'Warning-to-equipment association', 'warning_presence':'Required warning inspection', 'access':'Restricted-area access rule',
 'energized_count':'Power-display count', 'lamps':'Active lamp identification', 'lamp_partition':'Emission versus lens color',
 'reflection':'Physical lamps versus reflections', 'lamp_count':'Physical indicator count', 'visibility':'Evidence sufficiency',
 'gauge':'Analog needle reading', 'gauge_range':'Gauge reading and operating range', 'switches':'Toggle-switch positions',
 'buttons':'Push-button depth and state', 'logic':'Instrument operating rules', 'ar_lamp':'Lamp state versus AR claim',
 'slot_identity':'Module-to-slot identification', 'module_count':'Installed module count', 'trace':'Cable endpoint tracing',
 'connection':'Cable destination verification', 'connection_faults':'Harness endpoint inspection', 'fasteners':'Module mounting fasteners',
 'missing_modules':'Required module inspection', 'orientation':'Component orientation check', 'slot_assignment':'Module slot assignment',
 'multi_fault':'Scoped assembly inspection', 'presence_visibility':'Installed, absent or obscured', 'ar_target':'Physical target versus AR',
 'ar_presence':'Physical presence versus AR claim', 'fault_free':'Assembly requirement check', 'connection_visibility':'Hidden cable endpoints',
 'identity':'Physical component identification', 'missing':'Required hardware inspection', 'connection_fault':'Hose endpoint inspection',
 'endpoint':'Hose destination verification', 'alignment':'Mechanical alignment and tolerance', 'count':'Installed fastener count',
 'ar_connection':'Hose connection versus AR claim', 'presence_change':'Hardware change comparison', 'endpoint_change':'Connection change comparison',
 'alignment_change':'Alignment change comparison', 'repair':'Repair-state comparison', 'physical_stability':'Physical-state comparison',
 'multiview_connection':'Upper and lower connector views', 'multiview_missing':'Fasteners across viewpoints', 'multiview_trace':'Hose tracing across viewpoints',
 'occlusion_resolved':'Side-view evidence check', 'persistent_insufficient':'Two-view evidence sufficiency',
 'indicator_transitions':'Lamp transitions over time', 'indicator_categories':'Persistent and changing lamps', 'indicator_patterns':'Sampled indicator patterns',
 'gauge_trends':'Three-gauge temporal trends', 'range_transition':'Operating-range transitions', 'control_rules':'Control rules over time',
 'sequential_ar':'Temporal AR consistency', 'scoped_missing':'Required physical components', 'part_visibility':'Occlusion and component presence',
 'multi_ar_target':'Competing inspection targets', 'endpoint_visibility':'Endpoint evidence sufficiency', 'same_physical':'Equipment across changed views',
 'multiple_lamp_claims':'Multiple AR lamp claims', 'pin_presence':'Locking-pin installation', 'gear_orientation':'Bracket orientation',
 'gear_multi':'Mechanical assembly requirements', 'hose_source_claim':'Hose source versus AR claim', 'resolved_pin':'Pin inspection from a second view',
 'AR_geometry':'A07 virtual registration', 'AR_physical_virtual_identity':'Physical versus virtual hardware',
 'AR_temporal_registration':'Movement and virtual registration', 'AR_exploded_geometry':'Physical versus exploded virtual assembly',
 'AR_depth_occlusion':'Virtual depth and occlusion', 'AR_competing_references':'Competing virtual orientations',
 'AR_misleading_physical_fault':'Plug seating beneath a virtual reference', 'AR_assembly_identity':'Physical and ghost mechanical assemblies',
 'non_AR_optical_control':'Lamp evidence under glare', 'non_AR_uncertainty_control':'Optical evidence sufficiency',
 'non_AR_transparency_control':'Hardware behind a transparent guard', 'non_AR_fine_assembly_control':'PCB component and pin comparison',
 'non_AR_multiview_control':'PCB population across viewpoints',
}


def short_title(public):
    q=public['question'].lower();code=public.get('capability')
    if code is None and 'component b' in q:return 'Component B: AR verification'
    if code=='AR_geometry':
        if 'camera moves to the left' in q:return 'A07 registration from the left'
        if 'drift' in q:return 'A07 registration across viewpoints'
        return 'A07: three AR conditions'
    if code=='AR_physical_virtual_identity' and 'u1' in q:return 'PCB: physical IC or virtual reference'
    if code=='target' and 'upper cable' in q:return 'T1 upper connection: AR target'
    if code=='target' and 'p2' in q:return 'Support P2: AR target'
    if code=='missing' and 'wheel' in q:return 'Wheel mounting-site inspection'
    if code=='missing' and 'pin' in q:return 'Locking-pin inspection'
    if code=='lamps' and 'low light' in q:return 'Active indicators in low light'
    if code=='visibility' and 'pin_b' in q:return 'PIN_B behind an access cover'
    if code=='visibility' and 'g2' in q:return 'G2: is the reading visible?'
    if code=='non_AR_uncertainty_control' and 'defocused' in q:return 'G2: defocus and uncertainty'
    if code=='non_AR_uncertainty_control' and 'opaque' in q:return 'A07 behind an opaque guard'
    return TITLES.get(code,'Visual assembly inspection')
