from Backend.dataset_contract import EXPECTED_TASKS,EXPECTED_THUMBNAILS
"""Offline production integration and isolated generation-planning tests."""
import copy,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from Backend import studio as s
from Backend.validation import run
from Backend.evaluation_plan import build,execute
sys.path.insert(0,str(s.ROOT/'Scripts'))
import task_factory as f
class SubmissionTests(unittest.TestCase):
 def test_production_routes(self):
    c=TestClient(s.app);self.assertEqual(c.get('/').status_code,200);self.assertIn('text/html',c.get('/').headers['content-type']);self.assertEqual(c.get('/api/unknown').status_code,404);self.assertEqual(c.get('/missing.jpg').status_code,404)
 def test_guided_demo_saved_only(self):
    rows=TestClient(s.app).get('/api/demo').json()['steps'];self.assertEqual(len(rows),9);self.assertTrue(all(r['task_id'] in s.catalog.tasks for r in rows));saved=[x for r in rows for x in r['saved_evaluations']];self.assertEqual(len(saved),4);self.assertTrue(all(x['source']=='actual_model_evaluation' for x in saved))
 def test_seeded_actual_config_parameters(self):
    base={'environment':'industrial','count':1,'seed':20261204,'fault':'none','ar':'misaligned','view':'front','lighting':'normal','occlusion':'none','sequence':'none','foreground':False,'background':True}
    a=f.plan(base);self.assertEqual(a,f.plan(base));b=f.plan({**base,'seed':20261205});self.assertNotEqual(a['configuration_sha256'],b['configuration_sha256']);self.assertNotEqual(list(a['frames'].values())[0]['configuration']['seeded_layout'],list(b['frames'].values())[0]['configuration']['seeded_layout']);self.assertEqual(len(a['frames']),3)
    bad=copy.deepcopy(a);bad['configuration_sha256']='0'*64
    with self.assertRaises(ValueError):f.require_plan(bad)
    for env in ['industrial','gear','aviation']:
        normal=f.plan({**base,'environment':env});optical=f.plan({**base,'environment':env,'lighting':'side'})
        for x,y in zip(normal['frames'].values(),optical['frames'].values()):self.assertEqual(x['configuration']['base']['equipment'],y['configuration']['base']['equipment'])
 def test_unreviewed_cannot_publish(self):
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'request.json';path.write_text('{}')
        with self.assertRaises((KeyError,FileNotFoundError,ValueError)):f.publish(path)
 def test_balanced_manifest(self):
    m=build(s.catalog);self.assertEqual(len(m['tasks']),40);self.assertEqual(len({r['task_id'] for r in m['tasks']}),40)
 def test_paid_batch_requires_consent(self):
    from types import SimpleNamespace
    with self.assertRaises(ValueError):execute(s.catalog,build(s.catalog),SimpleNamespace(authorize_paid=False))
 def test_validation_endpoint_real_run(self):
    with tempfile.TemporaryDirectory() as tmp,patch('Backend.validation.ROOT',s.ROOT):
        r=TestClient(s.app).post('/api/validate').json();self.assertTrue(r['passed']);self.assertEqual(len(r['mutation_tests']),11);self.assertEqual(r['validated_records'],EXPECTED_TASKS)
if __name__=='__main__':
 suite=unittest.defaultTestLoader.loadTestsFromTestCase(SubmissionTests);r=unittest.TextTestRunner(verbosity=2).run(suite)
 out=s.ROOT/'Reports';out.mkdir(exist_ok=True);(out/'submission_tests.json').write_text(json.dumps({'tests':r.testsRun,'passed':r.wasSuccessful(),'failures':[(str(a),b) for a,b in r.failures+r.errors]},indent=2));sys.exit(0 if r.wasSuccessful() else 1)
