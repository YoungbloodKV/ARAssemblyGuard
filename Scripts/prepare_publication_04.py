"""Build a separate licensed, privacy-filtered release. Never edit source benchmark."""
import argparse,ast,collections,hashlib,json,os,re,shutil,zipfile
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Publication/ARAssemblyGuard'
EXCLUDED={'VR_002','VR_003','VR_006','VR_007','HZ_003','HZ_003_B','HZ_004','HZ_004_B','HZ_006','HZ_006_B'}
TEXT={'.py','.md','.txt','.json','.jsonl','.yaml','.yml','.ini','.bat','.ps1','.toml','.ts','.tsx','.js','.css','.html','.example','.uproject','.gitignore','.gitattributes'}
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def clean(s):
    variants={str(ROOT),ROOT.as_posix(),str(ROOT).replace('\\','\\\\')}
    for prefix in sorted(variants,key=len,reverse=True):s=s.replace(prefix,'PROJECT_ROOT')
    # Remaining user-home paths in historical tool evidence are privacy-only provenance.
    home=str(Path.home())
    for prefix in [home.replace('\\','\\\\'),home,home.replace('\\','/')]:s=s.replace(prefix,'USER_HOME')
    return s
def copy(src,dst,changed):
    dst.parent.mkdir(parents=True,exist_ok=True);data=src.read_bytes()
    if src.suffix.lower() in TEXT or src.name in ['Dockerfile','Caddyfile','.dockerignore','.gitignore','.gitattributes']:
        s=data.decode('utf-8-sig');s2=clean(s)
        if src.suffix=='.ini':s2=re.sub(r'(?ms)^\[/Script/AndroidFileServerEditor\.AndroidFileServerRuntimeSettings\].*?(?=^\[|\Z)','',s2)
        if s!=s2:
            data=s2.encode('utf-8');changed.append({'file':dst.relative_to(OUT).as_posix(),'original_sha256':sha(src),'distribution_sha256':hashlib.sha256(data).hexdigest(),'change':'Private provenance paths / Android development token section removed; source untouched'})
    dst.write_bytes(data)
def tree(folder,dest,changed,suffixes=None):
    for p in sorted(folder.rglob('*')):
        if p.is_file() and not any(x in p.parts for x in ['__pycache__','node_modules','.git']) and p.suffix not in ['.pyc','.tmp','.log'] and (suffixes is None or p.suffix in suffixes):copy(p,dest/p.relative_to(folder),changed)

def build():
    if OUT.exists():raise ValueError('Staging revision exists; do not overwrite it. Finish/verify/seal the existing copy.')
    OUT.mkdir(parents=True);changed=[]
    for name in ['README.md','SUBMISSION_CHECKLIST.md','THIRD_PARTY_NOTICES.md','requirements.txt','Dockerfile','compose.yaml','compose.https.yaml','.dockerignore','.env.example','START.bat','STOP.bat','SETUP.bat','VALIDATE.bat','DEMO.bat','Launch-Studio.ps1']:
        copy(ROOT/name,OUT/name,changed)
    for name in ['Backend','Scripts','Deployment']:tree(ROOT/name,OUT/name,changed,{'.py','.txt','.example','.yaml','.ps1'} if name!='Deployment' else None)
    for p in (ROOT/'Frontend/studio').glob('*'):
        if p.is_file() and (p.name in ['package.json','package-lock.json','index.html'] or p.suffix in ['.ts','.js','.json'] and 'tsbuildinfo' not in p.name):copy(p,OUT/p.relative_to(ROOT),changed)
    for name in ['src','tests']:tree(ROOT/'Frontend/studio'/name,OUT/'Frontend/studio'/name,changed)
    for p in (ROOT/'Documentation').iterdir():
        if p.is_file():copy(p,OUT/'Documentation'/p.name,changed)
    tree(ROOT/'Evaluation',OUT/'Evaluation',changed,{'.json','.md'})
    tree(ROOT/'Results',OUT/'Results',changed,{'.json','.jsonl'})
    tree(ROOT/'Presentation/Final_04',OUT/'Presentation/Final_04',changed)
    # Explicit dataset allowlist; no historical contact sheets or restricted originals.
    folder=Path('Dataset/Unified/Stage7_AR_Revision_04');manifest=read(ROOT/folder/'manifest.json');inputs=read(ROOT/folder/'model_inputs.json')
    excluded=[r for r in manifest['inventory'] if r['source_stage']=='4D' and r['source_id'] in EXCLUDED]
    assert len(excluded)==10
    bad={r['task_id'] for r in excluded};keep=[r for r in manifest['inventory'] if r['task_id'] not in bad]
    images={p for r in keep for p in r['images']};denied={p for r in excluded for p in r['images']}
    assert not images&denied
    for p in images:copy(ROOT/folder/p,OUT/folder/p,changed)
    for r in keep:copy(ROOT/folder/r['ground_truth'],OUT/folder/r['ground_truth'],changed)
    kept_inputs=[r for r in inputs if r['task_id'] not in bad]
    write(OUT/folder/'model_inputs.json',kept_inputs)
    manifest.update(validated_tasks=len(keep),inventory=keep,images={p:h for p,h in manifest['images'].items() if p in images},unique_images=len(images),stage_counts=dict(collections.Counter(r['source_stage'] for r in keep)),model_inputs_sha256=sha(OUT/folder/'model_inputs.json'),distribution_revision='Public_04_license_filtered',publication_policy='Dataset/publication_policy.json')
    write(OUT/folder/'manifest.json',manifest)
    tree(ROOT/'Dataset/Imports',OUT/'Dataset/Imports',changed)
    registry=read(ROOT/'Dataset/imports.json')
    for entry in registry:
        target=OUT/entry['folder'];m=read(target/'manifest.json')
        m['ground_truth_hashes']={name:sha(target/name) for name in m['ground_truth_hashes']}
        write(target/'manifest.json',m);entry['manifest_sha256']=sha(target/'manifest.json')
    write(OUT/'Dataset/imports.json',registry)
    policy={'schema':'aag.publication-policy.v1','revision':'Public_04','eligible_tasks':128,'eligible_images':134,'offline_checks':282,'active_thumbnails':110,'local_preserved_tasks':138,'local_preserved_images':144,'excluded_task_ids':sorted(bad),'excluded_image_sha256':[manifest0 for p,manifest0 in read(ROOT/folder/'manifest.json')['images'].items() if p in denied],'reason':'Owner directs exclusion of Electrical Wire asset with AI usage marked No','original_images_and_answers_unchanged':True}
    write(OUT/'Dataset/publication_policy.json',policy)
    license_report={'excluded_tasks':excluded,'eligible_tasks':128,'eligible_images':134,'excluded_count':10,'transformer_only_retained':['VR_001','VR_004','HZ_001','HZ_001_B','HZ_002','HZ_002_B','HZ_005','HZ_005_B','HZ_005_C','HZ_005_D','HZ_007'],'additional_4D_retained':['VR_005','VR_008','HZ_008'],'review':'All 144 evidence frames inspected in contact sheets; retained transformer and adjacent-view frames inspected full resolution. Stage4B asset inventory and Stage4D camera/task provenance cross-checked.','balanced_plan_excluded_overlap':sorted(bad&{r['task_id'] for r in read(ROOT/'Evaluation/balanced_40.json')['tasks']}),'presentation_restricted_overlap':sorted(bad&{g['id'] for g in read(ROOT/'Presentation/Final_04/manifest.json')['groups']})}
    assert not license_report['balanced_plan_excluded_overlap'] and not license_report['presentation_restricted_overlap']
    write(ROOT/'Reports/license_scope_04.json',license_report);write(OUT/'Reports/license_scope_04.json',license_report)
    # Reuse only allowed derivative thumbnails; old unused JPEGs are not published.
    for name in ['public','dist']:
        src=ROOT/'Frontend/studio'/name;dest=OUT/'Frontend/studio'/name
        for p in src.iterdir():
            if p.is_file() and p.name not in ['thumbnail_manifest.json','preview_selection.json']:copy(p,dest/p.name,changed)
        if (src/'assets').exists():tree(src/'assets',dest/'assets',changed)
        thumb=read(src/'thumbnail_manifest.json');thumb['tasks']={k:v for k,v in thumb['tasks'].items() if k not in bad}
        names={v['url'].split('/')[-1] for v in thumb['tasks'].values()}
        thumb['files']={k:v for k,v in thumb['files'].items() if k in names}
        thumb.update(tasks_count=128,unique_thumbnails=len(names),bytes=sum(v['bytes'] for v in thumb['files'].values()))
        assert len(names)==110
        write(dest/'thumbnail_manifest.json',thumb)
        for p in names:copy(src/'thumbnails'/p,dest/'thumbnails'/p,changed)
    copy(ROOT/'Frontend/studio/public/preview_selection.json',OUT/'Frontend/studio/public/preview_selection.json',changed)
    # Separate local Unreal project: full available scripts, procedural factory closure, no raw Fab assets.
    ue=OUT/'UnrealGeneration'
    for name in ['ARAssemblyGuard.uproject','GENERATE.bat','requirements.txt','THIRD_PARTY_NOTICES.md']:copy(ROOT/name,ue/name,changed)
    for name in ['Scripts','Backend']:tree(ROOT/name,ue/name,changed,{'.py','.txt'})
    for p in (ROOT/'Config').glob('Default*.ini'):copy(p,ue/'Config'/p.name,changed)
    if (ROOT/'Source').exists():tree(ROOT/'Source',ue/'Source',changed)
    deps=read(ROOT/'Dataset/Generated/gen_31647d80ffaaf900/runtime/factory_asset_dependencies.json')
    assert len(deps['game_packages'])==55 and not any('/Fab/' in p for p in deps['game_packages'])
    for pkg in deps['game_packages']:
        p=ROOT/'Content'/pkg.removeprefix('/Game/');found=[p.with_suffix(e) for e in ['.uasset','.umap'] if p.with_suffix(e).exists()]
        assert len(found)==1;copy(found[0],ue/found[0].relative_to(ROOT),changed)
    for env in ['industrial','avionics','gear']:copy(ROOT/'Saved/ARAssemblyGuard/Checkpoint'/env/'inventory.json',ue/'Saved/ARAssemblyGuard/Checkpoint'/env/'inventory.json',changed)
    proof=ROOT/'Dataset/Generated/gen_31647d80ffaaf900'
    tree(proof/'runtime',OUT/'Evidence/Factory/runtime',changed,{'.json'})
    for name in ['request.json','visual_review.json']:copy(proof/name,OUT/'Evidence/Factory'/name,changed)
    for rel in ['docker_smoke_04.json','validation_latest.json','resource_audit.json','application_tests_04.json','model_inventory_04.json']:
        if (ROOT/'Reports'/rel).exists():copy(ROOT/'Reports'/rel,OUT/'Reports'/rel,changed)
    for name in ['UNREAL_GENERATION.md','REPRODUCIBILITY.md']:copy(ROOT/'Documentation'/name,ue/'Documentation'/name,changed)
    (ue/'README.md').write_text('# Local Unreal generation project\n\nRun from this directory with your licensed UE 5.6.1 installation. Install requirements.txt in a local Python environment, then run `python Scripts/task_factory.py plan --environment industrial --count 1 --seed 20261204 --ar misaligned`. Use `run` with `--ue-root YOUR_ENGINE_ROOT` for genuine new rendering; review every candidate before `publish`. No cloud GPU is required. See Documentation/UNREAL_GENERATION.md.\n\nThe 55 measured factory asset dependencies and all available project Python source are included. No C++ Source directory existed in the supplied checkpoint; none was removed. Engine files and raw Fab meshes are omitted. Historical external-asset workflows require separate licensed assets and must not publish restricted Electrical Wire evidence. This source project does not include the hosted benchmark; copy a newly reviewed import and merge its registry entry into the separate app when authorized.\n',encoding='utf-8')
    (OUT/'.gitignore').write_text('.env\n.env.*\n!.env.example\n!*.env.example\n.venv*/\nnode_modules/\n__pycache__/\n*.pyc\n*.log\n*.zip\n*.pem\n*.key\nIntermediate/\nDerivedDataCache/\nBinaries/\nbackups/\nResults/hosted_budget/\nResults/comparisons/\n',encoding='utf-8')
    (OUT/'.gitattributes').write_text('* -text\n',encoding='utf-8')
    write(OUT/'Reports/privacy_export_04.json',{'policy':'Only distribution copy changes; 128 questions/answers and ordered original image bytes equivalent. Source-provenance paths normalized, not scene measurements. Original source-file hashes in historical records remain provenance hashes, not hashes of sanitized copies.','files':changed})
    print(json.dumps({'folder':str(OUT),'tasks':128,'images':134,'excluded':10,'sanitized_files':len(changed)}))

def audit():
    issues=[];files=[];text_count=0
    secret_patterns=[rb'sk-(?:proj-)?[A-Za-z0-9_\-]{24,}',rb'AIza[0-9A-Za-z_\-]{30,}',rb'gh[pousr]_[A-Za-z0-9]{30,}',rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----']
    private=Path.home().name.encode()
    for p in sorted(OUT.rglob('*')):
        if not p.is_file() or '__pycache__' in p.parts or p.suffix=='.pyc':continue
        rel=p.relative_to(OUT).as_posix();data=p.read_bytes()
        if p.name in ['package_manifest.json','publication_audit_04.json']:continue
        kind='unreal_package' if p.suffix in ['.uasset','.umap'] else 'image' if p.suffix in ['.png','.jpg','.jpeg'] else 'text/source'
        if p.stat().st_size>50*1024**2:issues.append({'file':rel,'type':'GitHub >50MiB'})
        if private.lower() in data.lower() or private.decode().encode('utf-16-le').lower() in data.lower():issues.append({'file':rel,'type':'private username'})
        if any(re.search(pattern,data) for pattern in secret_patterns):issues.append({'file':rel,'type':'credential/private key pattern'})
        if p.suffix=='.py':ast.parse(data.decode('utf-8-sig'),filename=rel)
        if kind=='text/source':text_count+=1
        if '/Fab/' in rel:issues.append({'file':rel,'type':'raw external asset'})
        files.append({'path':rel,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),'class':kind})
    result={'files_scanned':len(files),'text_files':text_count,'bytes':sum(x['bytes'] for x in files),'largest_files':sorted(files,key=lambda r:r['bytes'],reverse=True)[:8],'findings':issues,'scope':'All intended files inventoried and scanned for known credentials, private username, raw Fab packages and GitHub limits. Text/source syntax and manifests checked. Not a formal security/legal audit.','files':files,'publication_authorized':False,'git_or_cloud_published':False}
    write(OUT/'Reports/publication_audit_04.json',result);write(ROOT/'Reports/publication_audit_04.json',{k:v for k,v in result.items() if k!='files'})
    print(json.dumps({k:v for k,v in result.items() if k not in ['files','largest_files']}));assert not issues

def seal():
    audit();files=[p for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc' and p.name!='package_manifest.json']
    manifest={'schema':'aag.package.v2','sealed_at_utc':datetime.now(timezone.utc).isoformat(),'files':{p.relative_to(OUT).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p)} for p in files}}
    write(OUT/'package_manifest.json',manifest)
    receipts=[]
    for kind in ['App','Unreal','Final']:
        archive=ROOT/'Submission'/f'ARAssemblyGuard_{kind}_2026-12-06_04.zip'
        if archive.exists():raise ValueError('Issued archive already exists; never overwrite')
        selected=[p for p in files if (kind=='Final' or (kind=='Unreal')==(p.relative_to(OUT).parts[0]=='UnrealGeneration'))]
        if kind=='App':selected=[p for p in selected if p.relative_to(OUT).parts[0] not in ['Presentation','Evidence']]
        # Every standalone archive gets a matching manifest; final is the public repository.
        mapping={p:(p.relative_to(OUT/'UnrealGeneration') if kind=='Unreal' else p.relative_to(OUT)) for p in selected}
        package={'schema':'aag.package.v2','files':{rel.as_posix():{'bytes':p.stat().st_size,'sha256':sha(p)} for p,rel in mapping.items()}}
        with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for p,rel in mapping.items():z.write(p,Path('ARAssemblyGuard')/rel)
            z.writestr('ARAssemblyGuard/package_manifest.json',json.dumps(package,indent=2))
        with zipfile.ZipFile(archive) as z:assert z.testzip() is None
        receipts.append({'archive':archive.relative_to(ROOT).as_posix(),'bytes':archive.stat().st_size,'sha256':sha(archive),'files':len(mapping)+1,'CRC_verified':True})
    write(ROOT/'Submission/archive_receipt_04.json',receipts);print(json.dumps(receipts,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['build','audit','seal']);args=parser.parse_args();globals()[args.action]()
