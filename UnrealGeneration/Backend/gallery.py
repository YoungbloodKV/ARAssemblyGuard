"""Presentation metadata from public questions and recorded capability codes only."""
import json
import re
from Backend.catalog import ROOT
from Backend.gallery_titles import short_title

ENVIRONMENTS = {'industrial':'Industrial cabinet','infrastructure':'Electrical infrastructure','cabinet':'Electrical cabinet',
                'aviation':'Instrument trainer','avionics':'Avionics rack','gear':'Mechanical assembly','pcb':'PCB inspection','portable':'Portable inspection rig'}
GROUPS = {
    'AR guidance': 'target equipment ar_target ar_presence ar_lamp ar_connection multi_ar_target multiple_lamp_claims hose_source_claim'.split(),
    'Spatial & 3D reasoning': 'spatial alignment orientation gear_orientation AR_geometry AR_temporal_registration AR_exploded_geometry AR_depth_occlusion AR_competing_references'.split(),
    'Physical & virtual identity': 'AR_physical_virtual_identity AR_misleading_physical_fault AR_assembly_identity'.split(),
    'Counting & identification': 'bolts supports cable_id connectors energized_count lamp_count module_count count identity slot_identity slot_assignment'.split(),
    'Indicators & controls': 'power health read_power lamps lamp_partition switches buttons logic ar_lamp control_rules'.split(),
    'Analog instruments': 'gauge gauge_range gauge_trends range_transition'.split(),
    'Connections & assemblies': 'trace connection connection_faults fasteners missing_modules multi_fault fault_free missing connection_fault endpoint scoped_missing pin_presence gear_multi non_AR_fine_assembly_control'.split(),
    'Optics & uncertainty': 'reflection visibility presence_visibility connection_visibility part_visibility endpoint_visibility persistent_insufficient non_AR_optical_control non_AR_uncertainty_control non_AR_transparency_control'.split(),
    'Multi-view & change': 'presence_change endpoint_change alignment_change repair physical_stability multiview_connection multiview_missing multiview_trace occlusion_resolved same_physical resolved_pin non_AR_multiview_control'.split(),
    'Temporal reasoning': 'indicator_transitions indicator_categories indicator_patterns sequential_ar'.split(),
    'Warnings & fictional rules': 'warning_association warning_presence access'.split(),
}
CAPABILITY_LABELS = {code: label for label, codes in GROUPS.items() for code in codes}


def display(public):
    title = short_title(public)
    return {'display_title': title, 'environment_label': ENVIRONMENTS.get(public['environment'], 'Environment unrecorded'),
            'capability_label': CAPABILITY_LABELS.get(public['capability']),
            'display_metadata_source': 'Existing public question and recorded metadata; no inferred difficulty or AR classification.'}


def attach(app, catalog):
    @app.get('/api/gallery')
    def gallery():
        path = ROOT / 'Frontend/studio/dist/thumbnail_manifest.json'
        if not path.exists():
            path = ROOT / 'Frontend/studio/public/thumbnail_manifest.json'
        thumbnails = json.loads(path.read_text(encoding='utf-8'))['tasks'] if path.exists() else {}
        result = []
        for task in catalog.tasks.values():
            public = catalog.public(task)
            thumb = thumbnails.get(task['id'], {})
            result.append({**public, **display(public), 'thumbnail_url': thumb.get('url', f'/api/tasks/{task["id"]}/images/0'), 'thumbnail_view_index':thumb.get('view_index',0)})
        from collections import Counter
        counts=Counter(row['display_title'] for row in result);seen=Counter()
        for row in result:
            title=row['display_title'];seen[title]+=1
            if counts[title]>1:row['display_title']=f'{title} · {seen[title]:02}'
        return result
