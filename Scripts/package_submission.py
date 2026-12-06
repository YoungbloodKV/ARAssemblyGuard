"""Create a bounded portable submission; no deletion, download or publishing."""
import argparse,hashlib,json,re,shutil,zipfile
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEFAULT='ARAssemblyGuard_2026-12-06_03'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def target(name):
    if not re.fullmatch(r'ARAssemblyGuard_[A-Za-z0-9_-]+',name):raise ValueError('Use a simple ARAssemblyGuard_ revision name, not a path.')
    p=(ROOT/'Submission'/name).resolve()
    if p.parent!=(ROOT/'Submission').resolve():raise ValueError('Outside submission directory')
    return p
def build(name):
    out=target(name)
    if out.exists():raise ValueError('This submission already exists. Use a new revision; seal only after testing.')
    out.mkdir(parents=True)
    def copy(p,rel=None):
        dest=out/(rel or p.relative_to(ROOT));dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
    for file_name in ['README.md','ARAssemblyGuard.uproject','requirements.txt','Dockerfile','compose.yaml','.dockerignore','.env.example','START.bat','DEMO.bat','STOP.bat','VALIDATE.bat','SETUP.bat','GENERATE.bat']:
        copy(ROOT/file_name)
    for folder,patterns in {'Backend':['*.py'],'Scripts':['*.py','*.txt'],'Frontend/studio':['package.json','package-lock.json','tsconfig*.json','vite.config.*','eslint.config.*','index.html']}.items():
        for pattern in patterns:
            for p in (ROOT/folder).glob(pattern):copy(p)
    for folder in ['Documentation','Reports','Evaluation','Frontend/studio/src','Frontend/studio/tests','Frontend/studio/public','Frontend/studio/dist','Dataset/Unified/Stage7_AR_Revision_04','Dataset/Imports','Results','Source']:
        for p in (ROOT/folder).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ['.pyc','.tmp']:copy(p)
    copy(ROOT/'Dataset/imports.json')
    # Sanitization applies ONLY to the distributable copy. Never edit source settings.
    removed=[]
    for p in (ROOT/'Config').glob('Default*.ini'):
        s=p.read_text(encoding='utf-8-sig');clean=re.sub(r'(?ms)^\[/Script/AndroidFileServerEditor\.AndroidFileServerRuntimeSettings\].*?(?=^\[|\Z)','',s)
        dest=out/'Config'/p.name;dest.parent.mkdir(exist_ok=True);dest.write_text(clean,encoding='utf-8')
        if s!=clean:removed.append(p.name+': Android File Server development settings including its token omitted')
    proof=ROOT/'Dataset/Generated/gen_31647d80ffaaf900'
    deps=read(proof/'runtime/factory_asset_dependencies.json')
    for pkg in deps['game_packages']:
        base=ROOT/'Content'/pkg.removeprefix('/Game/');found=[base.with_suffix(ext) for ext in ['.uasset','.umap'] if base.with_suffix(ext).exists()]
        if len(found)!=1:raise ValueError('Missing or ambiguous required package: '+pkg)
        copy(found[0])
    for env in ['industrial','avionics','gear']:copy(ROOT/'Saved/ARAssemblyGuard/Checkpoint'/env/'inventory.json')
    for p in (proof/'runtime').rglob('*.json'):copy(p,Path('Evidence/Factory/runtime')/p.relative_to(proof/'runtime'))
    for rel in ['request.json','visual_review.json']:copy(proof/rel,Path('Evidence/Factory')/rel)
    for src,dest in [('Saved/ARAssemblyGuard/Application_Integration_01/test_results.json','Evidence/original_application_tests.json'),('Saved/ARAssemblyGuard/Stage7/Complexity_Revision_04/visual_reviews.json','Evidence/AR4_visual_reviews.json'),('Saved/ARAssemblyGuard/Stage7/Complexity_Revision_04/export_checkpoint.json','Evidence/AR4_export_checkpoint.json')]:copy(ROOT/src,Path(dest))
    (out/'Evidence/package_policy.json').write_text(json.dumps({'revision':name,'source_root':'Original development workspace remains unchanged','config_sanitization':removed,'dataset':'Frozen 137-task canonical export plus separately reviewed 1-task import','factory_assets':len(deps['game_packages']),'not_included':['Unreal Engine installation','Python virtual environment','node_modules','API keys or .env','Fab source meshes unused by supported factory','Earlier superseded datasets','DerivedDataCache and Intermediate'],'source_cpp_present':(ROOT/'Source').exists()},indent=2))
    print(out)
def seal(name):
    out=target(name)
    if not (out/'README.md').is_file():raise ValueError('Build the package first')
    files=[p for p in out.rglob('*') if p.is_file() and p.name!='package_manifest.json' and '__pycache__' not in p.parts and p.suffix!='.pyc']
    unexpected=[str(p.relative_to(out)) for p in files if p.name=='.env' or '.venv-app' in p.parts or 'node_modules' in p.parts or p.suffix=='.log']
    if unexpected:raise ValueError('Unapproved artifact in package: '+str(unexpected))
    manifest={'schema':'aag.submission.v1','sealed_at_utc':datetime.now(timezone.utc).isoformat(),'files':{p.relative_to(out).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(files)},'file_count':len(files),'bytes':sum(p.stat().st_size for p in files),'excluded_from_archive':'Python __pycache__/.pyc created by package smoke tests; package_manifest is the hash index and cannot hash itself.'}
    (out/'package_manifest.json').write_text(json.dumps(manifest,indent=2))
    archive=out.with_suffix('.zip')
    if archive.exists():raise ValueError('Archive already sealed. Use a new revision; never overwrite an issued archive.')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in files+[out/'package_manifest.json']:z.write(p,Path(name)/p.relative_to(out))
    with zipfile.ZipFile(archive) as z:
        if z.testzip():raise ValueError('Archive CRC verification failed')
    receipt={'folder':str(out),'archive':str(archive),'archive_bytes':archive.stat().st_size,'archive_sha256':sha(archive),'files':len(files)+1,'archive_crc_verified':True}
    (ROOT/'Reports/package_receipt.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['build','seal']);p.add_argument('--name',default=DEFAULT);a=p.parse_args();(build if a.action=='build' else seal)(a.name)
