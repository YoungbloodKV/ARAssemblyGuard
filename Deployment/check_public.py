"""Read-only HTTPS checks from the machine/network actually running this command."""
import argparse,json
from datetime import datetime,timezone
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Backend.dataset_contract import EXPECTED_TASKS,EXPECTED_CHECKS
from urllib.parse import urlsplit
from urllib.request import urlopen

def main():
    p=argparse.ArgumentParser();p.add_argument('url');p.add_argument('--network-label',required=True);p.add_argument('--output',default='Reports/public_access_check.json');a=p.parse_args()
    base=a.url.rstrip('/');u=urlsplit(base)
    if u.scheme!='https' or not u.hostname or u.path not in ('','/') or u.username or u.password or u.query or u.fragment:raise ValueError('Use a plain public HTTPS origin')
    checks=[]
    def get(path):
        with urlopen(base+path,timeout=30) as r:return r.read()
    def test(name,condition):
        checks.append({'name':name,'passed':bool(condition)})
        if not condition:raise AssertionError(name)
    report={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'url':base,'network_label_operator_supplied':a.network_label,'checks':checks,'paid_calls':0}
    try:
        health=json.loads(get('/api/health'));test('HTTPS_certificate_and_catalog',health['tasks']==EXPECTED_TASKS and not health['warnings'])
        rows=json.loads(get('/api/gallery'));test('gallery',len(rows)==EXPECTED_TASKS)
        test('original_image',get('/api/tasks/'+rows[0]['id']+'/images/0').startswith(b'\x89PNG'))
        test('recorded_history',len(json.loads(get('/api/history'))['records'])>=7)
        test('guided_demo',len(json.loads(get('/api/demo'))['steps'])==9)
        test('CPU_mode',not json.loads(get('/api/modes'))['live_generation_available'])
        test('frontend',b'<html' in get('/').lower());report['passed']=True
    except Exception as exc:report.update(passed=False,error_type=type(exc).__name__,error=str(exc))
    dest=Path(a.output);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
