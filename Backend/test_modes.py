from Backend.dataset_contract import EXPECTED_TASKS,EXPECTED_THUMBNAILS
"""Offline mode, hosting and generation dispatch checks. No render or API call."""
import json,os,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch,Mock
from fastapi.testclient import TestClient
from Backend import studio as s,modes
sys.path.insert(0,str(s.ROOT/"Scripts"))

class ModeTests(unittest.TestCase):
 def setUp(self):
    self.env=patch.dict(os.environ,{'AAG_DEPLOYMENT':'local','AAG_ENABLE_GENERATION':'0','AAG_OPERATOR_TOKEN':'','AAG_PUBLIC_ORIGIN':''});self.env.start();self.addCleanup(self.env.stop);self.c=TestClient(s.app)
 def test_standalone_ready_without_unreal(self):
    d=self.c.get('/api/modes').json();self.assertTrue(d['dataset_mode']);self.assertFalse(d['live_generation_available']);self.assertEqual(self.c.get('/api/health').json()['tasks'],EXPECTED_TASKS)
 def test_seeded_retrieval_reproducible_and_filtered(self):
    args={'seed':42,'evidence':'ar'};a=self.c.get('/api/retrieve',params=args).json();b=self.c.get('/api/retrieve',params=args).json();self.assertEqual(a,b);self.assertEqual(a['pool_size'],12);self.assertTrue(a['task']['ar_specific']);self.assertIn('not_generation',a['operation']);self.assertNotIn('reference',a['task']);self.assertNotIn('configuration',a['task'])
 def test_retrieval_empty_and_seed_bounds(self):
    self.assertEqual(self.c.get('/api/retrieve',params={'seed':42,'query':'nonexistent-837589'}).status_code,404);self.assertEqual(self.c.get('/api/retrieve',params={'seed':-1}).status_code,422)
 def test_planning_is_pure_and_deterministic(self):
    import task_factory as f
    with patch.object(f,'prepare',side_effect=AssertionError('Planning must not prepare files')):
        a=self.c.post('/api/factory/plan',json={'seed':100}).json();b=self.c.post('/api/factory/plan',json={'seed':100}).json();d=self.c.post('/api/factory/plan',json={'seed':101}).json()
    self.assertEqual(a,b);self.assertNotEqual(a['configuration_sha256'],d['configuration_sha256']);self.assertEqual(a['planned_captures'],3);self.assertEqual(a['status'],'plan_only_no_render')
 def test_generation_disabled_without_worker(self):
    with patch('Backend.modes.subprocess.run',side_effect=AssertionError('No worker permitted')):
        self.assertEqual(self.c.post('/api/factory/generate',json={}).status_code,503)
 def test_invalid_configuration_rejected(self):
    for body in [{'count':5},{'environment':'invented'},{'seed':-1},{'command':'injected'},{'environment':'aviation','fault':'missing'}]:
        self.assertEqual(self.c.post('/api/factory/plan',json=body).status_code,422,body)
 def test_hosted_operator_gate_before_provider_or_generation(self):
    with patch.dict(os.environ,{'AAG_DEPLOYMENT':'public','AAG_OPERATOR_TOKEN':'test-only-operator'}):
        for url in ['/api/ai/confirmation','/api/ai/evaluate/x','/api/factory/generate']:
            self.assertEqual(self.c.post(url,json={}).status_code,403)
        self.assertEqual(self.c.post('/api/factory/generate',json={},headers={'Authorization':'Bearer test-only-operator'}).status_code,503)
 def test_hosted_unconfigured_operator_disables_paid_providers(self):
    with patch.dict(os.environ,{'AAG_DEPLOYMENT':'public','AAG_OPERATOR_TOKEN':''}),patch('Backend.ai_workbench.providers',return_value={'openai':{'configured':True,'model':'test'},'gemini':{'configured':True,'model':'test'}}):
        self.assertTrue(all(not p['configured'] for p in self.c.get('/api/ai/providers').json().values()))
 def test_public_same_origin_allowed_cross_origin_rejected(self):
    with patch.dict(os.environ,{'AAG_DEPLOYMENT':'public','AAG_PUBLIC_ORIGIN':'https://studio.example.test'}):
        self.assertEqual(self.c.post('/api/factory/plan',json={},headers={'Origin':'https://studio.example.test'}).status_code,200)
        self.assertEqual(self.c.post('/api/factory/plan',json={},headers={'Origin':'https://untrusted.example'}).status_code,403)
 def test_click_dispatch_constructs_bounded_job_without_executing(self):
    import task_factory as f
    old=dict(modes.JOBS);modes.JOBS.clear()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'request.json';path.write_text(json.dumps({'run_id':'test-dispatch-only'}))
            with patch('Backend.modes.capability',return_value={'live_generation_available':True}),patch.object(f,'prepare',return_value=path) as prepare,patch('Backend.modes.WorkerThread') as thread:
                r=self.c.post('/api/factory/generate',json={'seed':123});self.assertEqual(r.status_code,200);self.assertEqual(r.json()['status'],'running');prepare.assert_called_once();thread.return_value.start.assert_called_once()
                self.assertEqual(self.c.get('/api/factory/jobs/'+r.json()['id']).json()['run_id'],'test-dispatch-only')
                self.assertEqual(self.c.post('/api/factory/generate',json={}).status_code,409)
    finally:modes.JOBS.clear();modes.JOBS.update(old)
 def test_hosted_validation_throttle(self):
    import time
    with patch.dict(os.environ,{'AAG_DEPLOYMENT':'public'}),patch('Backend.presentation.LAST_VALIDATION',time.monotonic()):
        self.assertEqual(self.c.post('/api/validate').status_code,429)

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ModeTests))
    p=s.ROOT/'Reports/mode_tests.json';p.parent.mkdir(exist_ok=True);p.write_text(json.dumps({'tests':result.testsRun,'passed':result.wasSuccessful(),'failures':[(str(t),e) for t,e in result.failures+result.errors],'paid_API_calls':0,'new_Unreal_captures':0,'dispatch_test':'Mock worker construction only; actual CLI proof remains separately recorded.'},indent=2))
    raise SystemExit(0 if result.wasSuccessful() else 1)
