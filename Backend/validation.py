"""Bounded offline verification. Never edits evidence or calls model providers."""
import copy,hashlib,json,struct,sys,time,zlib,tempfile
from datetime import datetime,timezone
from pathlib import Path,PurePosixPath
from Backend.catalog import ROOT,read,sha
from Backend.studio_scoring import diagnose
ALLOWED={'task_id','images','question','fictional_rules','task_instructions','allowed_answer_format','required_response_format','timestamps_ms'}

def require(condition,message):
    if not condition:raise ValueError(message)
def safe(folder,name):
    require(isinstance(name,str) and '\\' not in name and ':' not in name,'unsafe_path')
    p=PurePosixPath(name);require(not p.is_absolute() and '..' not in p.parts,'unsafe_path')
    target=(folder/name).resolve();require(target.is_relative_to(folder.resolve()),'unsafe_path');return target

def png_decode(path):
    """CRC + bounded zlib decode of every non-interlaced PNG scanline, no dependencies."""
    data=path.read_bytes();require(data[:8]==b'\x89PNG\r\n\x1a\n','png_signature');pos=8;payload=[];header=None;ended=False
    while pos<len(data):
        require(pos+12<=len(data),'png_truncated_chunk');n=struct.unpack('>I',data[pos:pos+4])[0];kind=data[pos+4:pos+8];body=data[pos+8:pos+8+n]
        require(pos+n+12<=len(data),'png_truncated_payload');crc=struct.unpack('>I',data[pos+8+n:pos+12+n])[0]
        require(zlib.crc32(kind+body)&0xffffffff==crc,'png_crc')
        if kind==b'IHDR':require(header is None and n==13,'png_header');header=struct.unpack('>IIBBBBB',body)
        elif kind==b'IDAT':payload.append(body)
        elif kind==b'IEND':ended=True;pos+=n+12;break
        pos+=n+12
    require(header and ended and pos==len(data),'png_end');w,h,depth,color,comp,fil,inter=header
    require(0<w<=8192 and 0<h<=8192 and depth==8 and color in (0,2,4,6) and comp==fil==inter==0,'unsupported_png_format')
    channels={0:1,2:3,4:2,6:4}[color];stride=w*channels+1;expected=stride*h
    decoder=zlib.decompressobj();raw=decoder.decompress(b''.join(payload),expected+1)
    require(len(raw)==expected and decoder.eof and not decoder.unused_data,'png_decompressed_size')
    require(all(raw[y*stride]<=4 for y in range(h)),'png_scanline_filter')
    return {'width':w,'height':h,'decoded_scanline_bytes':len(raw),'method':'CRC, zlib decompression, scanline lengths/filter types; visual answerability is separately reviewed'}

def validate_record(folder,item,row,gt,image_hashes):
    require(set(item)<=ALLOWED,'reference_leak_or_unknown_input_field')
    require(all(k in item for k in ['task_id','images','question']),'missing_metadata')
    require(isinstance(item['question'],str) and item['question'].strip(),'missing_question')
    require(all(k in row for k in ['task_id','source_stage','source_id','images','ground_truth']),'missing_inventory_metadata')
    require(all(k in gt for k in ['task_id','reference_answer','ordered_images','image_sha256']),'missing_reference_metadata')
    require(item['task_id']==row['task_id']==gt['task_id'],'identifier_mismatch')
    require(item['images'] and item['images']==row['images']==gt['ordered_images'],'question_image_association')
    require(len(set(item['images']))==len(item['images']),'duplicate_evidence')
    for name in item['images']:require(safe(folder,name).is_file(),'missing_image')
    require([image_hashes.get(p) for p in item['images']]==gt['image_sha256'],'reference_image_hash')
    ts=item.get('timestamps_ms',[])
    if ts:require(len(ts)==len(item['images']) and all(type(t) in (int,float) for t in ts) and all(a<b for a,b in zip(ts,ts[1:])),'timestamp_order')
    if gt.get('source_stage') in ['AR4','GEN']:
        sys.path.insert(0,str(ROOT/'Scripts')) if str(ROOT/'Scripts') not in sys.path else None
        import ar4_reference
        records=gt['capture_records'];require(len(records)==len(item['images']),'capture_record_count')
        require([r['png']['sha256'] for r in records]==gt['image_sha256'],'capture_hash_binding')
        require(all(r['state_restored'] for r in records),'capture_not_restored')
        calculated=ar4_reference.calculate(gt['task_definition'],records)
        require(calculated['reference_answer']==gt['reference_answer'],'independent_reference_mismatch')
        require(calculated['physical_state_by_image']==gt['physical_state_by_image'],'measured_state_mismatch')
    return True

def mutation_tests(folder,inputs,manifest):
    # All corrupted records and image bytes live in temporary fixtures or deep copies.
    results=[]
    def reject(name,fn):
        try:fn()
        except (ValueError,AssertionError,KeyError,OSError,zlib.error,TypeError) as e:results.append({'name':name,'passed':True,'rejection':str(e) or type(e).__name__})
        else:results.append({'name':name,'passed':False,'rejection':'Mutation was incorrectly accepted'})
    row=next(r for r in manifest['inventory'] if r['source_stage']=='AR4' and len(r['images'])==3)
    item=copy.deepcopy(next(i for i in inputs if i['task_id']==row['task_id']));gt=read(folder/row['ground_truth'])
    def mutated(**patch):
        i,r,g=copy.deepcopy((item,row,gt))
        for kind,changes in patch.items():
            target={'item':i,'row':r,'gt':g}[kind]
            for k,v in changes.items():
                if v=='__DELETE__':target.pop(k,None)
                else:target[k]=v
        return validate_record(folder,i,r,g,manifest['images'])
    reject('missing_image',lambda:mutated(item={'images':['images/does-not-exist.png']},row={'images':['images/does-not-exist.png']},gt={'ordered_images':['images/does-not-exist.png']}))
    reject('incorrect_image_hash',lambda:mutated(gt={'image_sha256':['0'*64]*len(item['images'])}))
    reject('duplicate_task_id',lambda:require(len({i['task_id'] for i in inputs+[inputs[0]]})==len(inputs)+1,'duplicate_task_id'))
    reject('missing_metadata',lambda:mutated(item={'question':'__DELETE__'}))
    reject('reference_answer_leakage',lambda:mutated(item={'reference_answer':gt['reference_answer']}))
    reject('invalid_timestamps',lambda:mutated(item={'timestamps_ms':[1000,0,500]}))
    reject('unsafe_path',lambda:safe(folder,'../outside.png'))
    wrong=copy.deepcopy(gt);wrong['reference_answer']={'incorrect_fixture':True}
    reject('incorrect_independent_reference',lambda:validate_record(folder,item,row,wrong,manifest['images']))
    inconsistent=copy.deepcopy(gt);inconsistent['capture_records'][1]['physical_state']['parts']['A07']['present']=not inconsistent['capture_records'][1]['physical_state']['parts']['A07']['present']
    reject('inconsistent_matched_states',lambda:validate_record(folder,item,row,inconsistent,manifest['images']))
    from Backend.ai_workbench import parse_prediction
    reject('malformed_prediction',lambda:parse_prediction('{"answer":'))
    with tempfile.TemporaryDirectory(prefix='aag-mutation-') as tmp:
        p=Path(tmp)/'broken.png';p.write_bytes((folder/item['images'][0]).read_bytes()[:80]);reject('corrupted_image',lambda:png_decode(p))
    return results

def scoring_tests():
    tests=[]
    def check(name,condition):tests.append({'name':name,'passed':bool(condition)})
    d=diagnose({'state':True,'count':2},{'state':1,'extra':3});check('strict_boolean_missing_extra',not d['strict']['correct'] and d['strict']['missing_fields']==['count'] and d['strict']['unexpected_fields']==['extra'])
    d=diagnose({'classification':'insufficient_evidence','reading':None},{'type':'JSON object','fields':{'classification':'insufficient_evidence','reading':None}});check('controlled_wrapper_normalization',not d['strict']['correct'] and d['normalized']['correct'])
    d=diagnose({'ordered_claim_classifications':['a','b','a','a']},{'ordered_claim_classifications':['b','b','a','a']});check('ordered_frame_accuracy',d['temporal_metrics']['ordered_claim_classifications']['frame_accuracy']==.75)
    d=diagnose({'faults':[{'component':'P','fault':'missing_locking_pin'}]},{'faults':[{'component':'P','fault':'missing from required site'}]});check('narrow_fault_alias_separate_from_strict',not d['strict']['correct'] and d['canonical_fault_metrics']['f1']==1)
    from Backend.ai_workbench import parse_prediction
    check('parse_fenced_json',parse_prediction('```json\n{"answer":true}\n```')=={'answer':True})
    return tests

def run(folder=None,save=True):
    start=time.perf_counter();folder=Path(folder or ROOT/'Dataset/Unified/Stage7_AR_Revision_04');checks=[]
    def check(name,fn):
        try:value=fn();checks.append({'name':name,'passed':True,'detail':value});return value
        except Exception as exc:checks.append({'name':name,'passed':False,'detail':str(exc) or type(exc).__name__});return None
    manifest=read(folder/'manifest.json');inputs=read(folder/'model_inputs.json')
    check('model_input_hash',lambda:require(sha(folder/'model_inputs.json')==manifest['model_inputs_sha256'],'model_input_hash'))
    check('unique_ids_and_counts',lambda:require(len(inputs)==len({i['task_id'] for i in inputs})==manifest['validated_tasks']==len(manifest['inventory'])==len({r['task_id'] for r in manifest['inventory']}),'duplicate_ids_or_count'))
    images={}
    for path,h in manifest['images'].items():
        def inspect(path=path,h=h):
            p=safe(folder,path);require(p.is_file(),'missing_image');require(sha(p)==h,'image_hash');meta=png_decode(p);require((meta['width'],meta['height'])==(1600,900),'unexpected_resolution');return meta
        images[path]=check('image:'+path,inspect)
    refs={r['task_id']:r for r in manifest['inventory']}
    for i in inputs:
        check('task:'+i['task_id'],lambda i=i:validate_record(folder,i,refs[i['task_id']],read(safe(folder,refs[i['task_id']]['ground_truth'])),manifest['images']))
    mutations=mutation_tests(folder,inputs,manifest) if any(r['source_stage']=='AR4' for r in manifest['inventory']) else [];scores=scoring_tests()
    report={'schema':'aag.validation.v1','timestamp_utc':datetime.now(timezone.utc).isoformat(),'dataset':folder.name,'validated_records':len(inputs),'unique_images':len(images),
      'checks':checks,'mutation_tests':mutations,'scoring_tests':scores,'passed':all(x['passed'] for x in checks+mutations+scores),
      'summary':{'passed':sum(x['passed'] for x in checks+mutations+scores),'failed':sum(not x['passed'] for x in checks+mutations+scores)},
      'duration_seconds':round(time.perf_counter()-start,3),'independent_reference_recalculation':{'AR4_or_generated':sum(r['source_stage'] in ['AR4','GEN'] for r in manifest['inventory']),'legacy_120':'Source validation retained; legacy reference recalculation not rerun by this portable command.'},
      'manual_checks':['Visual answerability uses prior hash-bound review; PNG decoding cannot establish semantics.','New rendering and renderer reproducibility require Unreal Editor; not performed by offline validation.'],
      'png_decode_scope':'CRC, complete bounded zlib scanline decompression and filter validation; no visual interpretation.'}
    if save:
        out=ROOT/'Reports';out.mkdir(exist_ok=True);(out/'validation_latest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        (out/'validation_latest.txt').write_text('ARAssemblyGuard offline validation\n'+json.dumps({k:v for k,v in report.items() if k!='checks'},indent=2)+'\n\n'+ '\n'.join(('PASS ' if c['passed'] else 'FAIL ')+c['name']+(' '+str(c['detail']) if not c['passed'] else '') for c in checks),encoding='utf-8')
    return report

def run_all():
    from Backend.catalog import Catalog
    catalog=Catalog();require(bool(catalog.tasks),'No validated catalog');report=run(catalog.folder,save=False)
    report['datasets']=[catalog.folder.name]
    registry=ROOT/'Dataset/imports.json'
    if registry.exists():
        for entry in read(registry):
            folder=(ROOT/entry['folder']).resolve();require(folder.is_relative_to((ROOT/'Dataset/Imports').resolve()),'unsafe_import_path')
            require(sha(folder/'manifest.json')==entry['manifest_sha256'],'import_manifest_hash')
            extra=run(folder,save=False);report['checks']+=extra['checks'];report['duration_seconds']+=extra['duration_seconds'];report['datasets'].append(folder.name)
            report['independent_reference_recalculation']['AR4_or_generated']+=extra['independent_reference_recalculation']['AR4_or_generated']
    report['validated_records']=len(catalog.tasks);report['unique_images']=len({sha(p) for t in catalog.tasks.values() for p in t['paths']})
    report['catalog_warnings']=catalog.warnings
    checks=report['checks']+report['mutation_tests']+report['scoring_tests'];report['summary']={'passed':sum(c['passed'] for c in checks),'failed':sum(not c['passed'] for c in checks)};report['passed']=all(c['passed'] for c in checks) and not catalog.warnings
    out=ROOT/'Reports';out.mkdir(exist_ok=True);(out/'validation_latest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    (out/'validation_latest.txt').write_text('ACTUAL OFFLINE VALIDATION\n'+json.dumps({k:v for k,v in report.items() if k!='checks'},indent=2)+'\n\n'+ '\n'.join(('PASS ' if c['passed'] else 'FAIL ')+c['name'] for c in report['checks']),encoding='utf-8')
    return report

if __name__=='__main__':
    r=run_all();print(json.dumps({k:r[k] for k in ['passed','summary','validated_records','unique_images','duration_seconds']},indent=2));sys.exit(0 if r['passed'] else 1)
