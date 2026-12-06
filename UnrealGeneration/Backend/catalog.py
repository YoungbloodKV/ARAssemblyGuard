"""Validated unified exports, with explicit legacy answer adapters. Never merge revisions."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
CANDIDATES=['Stage7_AR_Revision_04','Stage7_Revision_02']

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def bounded(root,relative):
    p=(root/relative).resolve()
    if not p.is_relative_to(root.resolve()) or not p.is_file():raise ValueError('Missing or unsafe dataset path')
    return p

def metadata(row,gt):
    original=gt.get('original_record',gt);spec=original.get('scenario',original.get('task_definition',original.get('reproducible_configuration',{})))
    result={k:row.get(k) for k in ['environment','difficulty','reasoning_category','AR_presence','AR_type','comparison_group','seed']}
    result['environment']=result['environment'] or spec.get('environment') or original.get('environment')
    result['reasoning_category']=result['reasoning_category'] or spec.get('rule')
    result['comparison_group']=result['comparison_group'] or spec.get('comparison_group')
    result['seed']=result['seed'] or spec.get('seed') or spec.get('random_seed') or original.get('seed')
    result['viewpoint']=spec.get('camera',original.get('camera_id'))
    result['physical_faults']=original.get('physical_faults',original.get('physical_faults_by_image',original.get('injected_error_category')))
    result['validation_status']='validated'
    result['metadata_policy']='Only source-record metadata; null means not recorded/adapted. Metadata is never sent to providers.'
    if 'AR_presence_by_image' in original:result['AR_presence']=original['AR_presence_by_image'];result['AR_type']=original['AR_type_by_image']
    # A visible overlay is not by itself an AR-reasoning task. Only AR4 has the audited category taxonomy.
    result['audited_AR_specific']=result['reasoning_category'].startswith('AR_') if row['source_stage'] in ['AR4','GEN'] else None
    return result

class Catalog:
    def __init__(self,root=ROOT):
        self.root=root;self.tasks={};self.aliases={};self.warnings=[];self.manifest={};self.folder=None
        for name in CANDIDATES:
            folder=root/'Dataset/Unified'/name
            try:self.load(folder);break
            except (OSError,ValueError,KeyError,AssertionError,TypeError) as exc:self.warnings.append(f'{name}: rejected invalid/incomplete export ({type(exc).__name__})')
        if not self.tasks:self.warnings.append('No complete validated unified export available.')
        registry=root/'Dataset/imports.json'
        if self.tasks and registry.exists():
            for entry in read(registry):
                try:
                    folder=(root/entry['folder']).resolve()
                    assert folder.is_relative_to((root/'Dataset/Imports').resolve())
                    assert sha(folder/'manifest.json')==entry['manifest_sha256']
                    manifest=read(folder/'manifest.json');assert manifest['status']=='validated_import'
                    for name,h in manifest['ground_truth_hashes'].items():assert sha(bounded(folder,name))==h
                    extra=Catalog.__new__(Catalog);extra.load(folder)
                    assert not (set(extra.tasks)&set(self.tasks))
                    self.tasks.update(extra.tasks);self.aliases.update(extra.aliases)
                except (OSError,ValueError,AssertionError,KeyError,TypeError):self.warnings.append('Rejected invalid generated import.')
    def load(self,folder):
        m=read(folder/'manifest.json');inputs=read(folder/'model_inputs.json')
        assert sha(folder/'model_inputs.json')==m['model_inputs_sha256']
        assert len(inputs)==m['validated_tasks']==len(m['inventory'])
        refs={x['task_id']:x for x in m['inventory']};assert len(refs)==len(inputs)
        for path,h in m['images'].items():assert sha(bounded(folder,path))==h
        tasks={};aliases={}
        for i in inputs:
            uid=i['task_id'];row=refs[uid];gt=read(bounded(folder,row['ground_truth']));assert uid==gt['task_id']
            assert i['images']==row['images']==gt['ordered_images']
            paths=[bounded(folder,p) for p in i['images']]
            assert [m['images'][p] for p in i['images']]==gt['image_sha256']
            original=gt.get('original_record',gt);answer=gt['reference_answer'];adapter='object'
            fmt=i.get('required_response_format',{})
            if not isinstance(answer,dict):
                adapter='scalar_to_answer';answer={'answer':answer};fmt={'type':'JSON object','fields':{'answer':'Requested scalar/list answer; see question and allowed choices.'}}
            if not fmt:fmt={'type':'JSON object','fields':list(answer)}
            rules='\n'.join(str(i[k]) for k in ['fictional_rules','task_instructions'] if i.get(k))
            if i.get('allowed_answer_format'):rules+='\nAllowed answers: '+json.dumps(i['allowed_answer_format'])
            meta=metadata(row,gt)
            tasks[uid]={'id':uid,'stage':row['source_stage'],'family':row.get('family',original.get('family',row['source_id'])),
               'question':i['question'],'rules':rules,'format':fmt,'difficulty':row.get('difficulty'),'timestamps':i.get('timestamps_ms',[]),
               'paths':paths,'portable_images':i['images'],'reference':answer,'original_reference':gt['reference_answer'],'adapter':adapter,
               'metadata':meta,'validation':original.get('visual_review',original.get('validation',{})),'ground_truth_path':folder/row['ground_truth']}
            aliases['Stage'+row['source_stage']+':'+row['source_id']]=uid
        self.tasks=tasks;self.aliases=aliases;self.manifest=m;self.folder=folder
    def get(self,uid):return self.tasks[self.aliases.get(uid,uid)]
    def public(self,t):
        # Fault types and physical/virtual state are revealed only through verification metadata.
        return {k:t[k] for k in ['id','stage','question','rules','format','timestamps']}|{'image_count':len(t['paths']),
            'environment':t['metadata']['environment'],'capability':t['metadata']['reasoning_category'],
            'ar_specific':t['metadata']['audited_AR_specific'],'validation_status':'validated'}
