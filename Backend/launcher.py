"""Single-server launcher. Stops only its nonce- and PID-verified service."""
import argparse,json,os,signal,subprocess,sys,time,uuid,webbrowser,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];STATE=ROOT/'Saved/Studio';PORT=8000

def health():
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{PORT}/api/health',timeout=2) as r:return json.load(r)
    except Exception:return None

def start(demo=False,browser=True):
    STATE.mkdir(parents=True,exist_ok=True);path=STATE/'service.json';live=health()
    if live:
        if live.get('application')!='ARAssemblyGuard Studio':raise RuntimeError('Port 8000 belongs to another service; it will not be stopped.')
        print('Existing studio is ready; reused without claiming process ownership.')
    else:
        if not (ROOT/'Frontend/studio/dist/index.html').is_file():raise RuntimeError('Prebuilt frontend missing. Run npm run build inside Frontend/studio during development.')
        token=uuid.uuid4().hex;env=os.environ.copy();env['AAG_INSTANCE']=token
        with (STATE/'server.log').open('ab') as log:
            proc=subprocess.Popen([sys.executable,'-m','uvicorn','Backend.studio:app','--host','127.0.0.1','--port',str(PORT)],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0,start_new_session=os.name!='nt')
        state={'pid':proc.pid,'instance':token,'port':PORT,'executable':sys.executable};path.write_text(json.dumps(state,indent=2))
        for _ in range(120):
            live=health()
            if live and live.get('instance')==token:
                state['launcher_pid']=proc.pid;state['pid']=live['pid'];path.write_text(json.dumps(state,indent=2));break
            if proc.poll() is not None:raise RuntimeError('Server exited. Inspect Saved/Studio/server.log.')
            time.sleep(.25)
        else:raise RuntimeError('Readiness timeout. Inspect Saved/Studio/server.log; rerun START after resolving the error.')
        print('Standalone studio ready with',live['tasks'],'validated tasks.')
    url=f'http://127.0.0.1:{PORT}/'+('?demo=1' if demo else '')
    if browser:webbrowser.open(url)
    print(url);return live

def stop():
    path=STATE/'service.json'
    if not path.is_file():print('No launcher-owned service record. Nothing stopped.');return
    state=json.loads(path.read_text());live=health()
    if not live or live.get('instance')!=state['instance'] or live.get('pid')!=state['pid']:
        print('No matching live owned process. Nothing stopped.');return
    os.kill(state['pid'],signal.SIGTERM)
    print('Stopped owned studio PID',state['pid'])

def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['start','demo','stop','validate']);parser.add_argument('--no-browser',action='store_true');args=parser.parse_args()
    if args.action=='stop':stop()
    elif args.action=='validate':
        from Backend.validation import run_all
        r=run_all();print(json.dumps(r['summary']));return 0 if r['passed'] else 1
    else:start(args.action=='demo',not args.no_browser)
    return 0
if __name__=='__main__':
    try:sys.exit(main())
    except Exception as exc:print('ARAssemblyGuard:',str(exc),file=sys.stderr);sys.exit(1)
