"""Actual isolated Docker build/start/persistence smoke; no AI calls or rendering.

Requires Docker with Compose. Run from the application root. Leaves its stopped
test volumes intact for inspection; does not touch an existing studio stack.
"""
import argparse,json,os,subprocess,time,uuid
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from Backend.dataset_contract import EXPECTED_TASKS,EXPECTED_CHECKS
from urllib.request import Request,urlopen
from urllib.error import HTTPError


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=18080);args=parser.parse_args()
    root=Path(__file__).resolve().parents[1];project='aag-smoke-'+uuid.uuid4().hex[:10]
    env={**os.environ,'AAG_BIND_PORT':str(args.port),'OPENAI_API_KEY':'','GEMINI_API_KEY':'','AAG_OPERATOR_TOKEN':''}
    command=['docker','compose','--project-name',project,'-f',str(root/'compose.yaml')]
    report={'project':project,'executed':False,'passed':False,'checks':[],'paid_calls':0,'new_renders':0}
    def run(*a):return subprocess.check_output([*command,*a],cwd=root,env=env,stderr=subprocess.STDOUT,text=True)
    def check(name,condition):
        report['checks'].append({'name':name,'passed':bool(condition)})
        if not condition:raise AssertionError(name)
    def get(path):
        with urlopen('http://127.0.0.1:'+str(args.port)+path,timeout=120) as r:return r.read()
    started=False
    try:
        run('version');report['executed']=True;run('config','--quiet');run('build');started=True;run('up','-d','--wait','--wait-timeout','180')
        health=json.loads(get('/api/health'));check('138_tasks_and_no_warnings',health['tasks']==EXPECTED_TASKS and not health['warnings'])
        check('original_history',len(json.loads(get('/api/history'))['records'])==7)
        check('nine_step_demo',len(json.loads(get('/api/demo'))['steps'])==9)
        gallery=json.loads(get('/api/gallery'));check('gallery_and_JPEG_thumbnail',len(gallery)==EXPECTED_TASKS and get(gallery[0]['thumbnail_url']).startswith(b'\xff\xd8'))
        check('original_PNG',get('/api/tasks/'+gallery[0]['id']+'/images/0').startswith(b'\x89PNG\r\n\x1a\n'))
        check('independent_reference','reference_answer' in json.loads(get('/api/tasks/'+gallery[0]['id']+'/reference')))
        with urlopen(Request('http://127.0.0.1:'+str(args.port)+'/api/validate',data=b'',method='POST'),timeout=120) as r:validation=json.load(r)
        check('actual_validation',validation['passed'] and validation['summary']=={'passed':EXPECTED_CHECKS,'failed':0})
        check('local_generation_unavailable',not json.loads(get('/api/modes'))['live_generation_available'])
        token=uuid.uuid4().hex
        code="from pathlib import Path;[(Path(d)/'.docker-persistence-proof').write_text('"+token+"') for d in ['Reports','Results']]"
        run('exec','-T','studio','python','-c',code)
        run('down');run('up','-d','--wait','--wait-timeout','180')
        code="from pathlib import Path;assert all((Path(d)/'.docker-persistence-proof').read_text()=='"+token+"' for d in ['Reports','Results']);print('preserved')"
        check('results_and_reports_persist_after_recreate','preserved' in run('exec','-T','studio','python','-c',code))
        check('history_after_recreate',len(json.loads(get('/api/history'))['records'])==7)
        check('validation_after_recreate',json.loads(get('/api/validation/latest'))['passed'])
        report['passed']=True
    except Exception as exc:
        report['error_type']=type(exc).__name__;report['error']=str(exc)[:1000]
    finally:
        if started:
            try:run('down')
            except Exception as exc:report['cleanup_error']=type(exc).__name__
        out=root/'Reports/docker_smoke_04.json';out.parent.mkdir(exist_ok=True);out.write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
    return 0 if report['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
