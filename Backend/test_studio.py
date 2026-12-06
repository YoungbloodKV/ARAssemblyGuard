from Backend.dataset_contract import EXPECTED_TASKS,EXPECTED_THUMBNAILS
"""No networked model calls. Provider adapters and result writes are isolated in tests."""
import ast,copy,hashlib,json,random,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from Backend import studio as s
from Backend.catalog import Catalog,bounded
from Backend.studio_scoring import diagnose
ROOT=s.ROOT
class StudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.client=TestClient(s.app);cls.tasks=list(s.catalog.tasks.values());cls.source_hashes={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'Results').glob('*') if p.is_file()}
    def test_01_discovery_and_dedup(self):
        self.assertEqual(len(self.tasks),EXPECTED_TASKS);self.assertEqual(len({t['id'] for t in self.tasks}),EXPECTED_TASKS)
        self.assertEqual(s.stats()['audited_AR_specific'],12);self.assertEqual(s.stats()['audited_non_AR_controls'],6)
        self.assertEqual(s.health()['warnings'],[])
    def test_02_all_reference_adapters(self):
        for t in self.tasks:
            self.assertIsInstance(t['reference'],dict)
            self.assertTrue(diagnose(t['reference'],t['reference'])['strict']['correct'])
            self.assertEqual(self.client.get('/api/tasks/'+t['id']+'/reference').status_code,200)
    def test_03_public_inputs_are_separate(self):
        public=self.client.get('/api/tasks').json()
        for t in public:
            self.assertFalse(set(t)&{'reference','original_reference','physical_state','virtual_state','seed','physical_faults','metadata','paths'})
        for t in self.tasks:
            prompt=s.ai.build_prompt(t)
            self.assertNotIn('reference_answer',prompt)
    def test_04_image_routes_and_order(self):
        for t in [next(t for t in self.tasks if len(t['paths'])==1),next(t for t in self.tasks if len(t['paths'])>1),next(t for t in self.tasks if t['timestamps'])]:
            for n,p in enumerate(t['paths']):
                res=self.client.get(f'/api/tasks/{t["id"]}/images/{n}')
                self.assertEqual(res.status_code,200);self.assertEqual(hashlib.sha256(res.content).hexdigest(),hashlib.sha256(p.read_bytes()).hexdigest())
        self.assertEqual(self.client.get('/api/tasks/missing/images/0').status_code,404)
        self.assertEqual(self.client.get('/api/tasks/'+self.tasks[0]['id']+'/images/-1').status_code,404)
    def test_05_path_escape_rejected(self):
        with self.assertRaises(ValueError):bounded(ROOT/'Dataset','../ARAssemblyGuard.uproject')
    def test_06_history_and_pilot(self):
        h=self.client.get('/api/history').json()
        # The immutable six-task pilot is a separate cohort; later genuine runs may be added.
        pilot=s.summary([r for r in h['records'] if r['task_id'].startswith('Stage6') and r['model']=='gpt-5.4-mini'])
        self.assertEqual(pilot['completed'],6)
        self.assertAlmostEqual(pilot['strict_accuracy'],1/6);self.assertAlmostEqual(pilot['normalized_accuracy'],2/6)
        self.assertAlmostEqual(pilot['known_cost_usd'],.0131055)
        self.assertEqual(pilot['runs_without_recorded_cost'],1)
        for r in h['records']:self.assertNotIn('reference',r);self.assertIn(r['resolved_task_id'],s.catalog.tasks)
    def test_07_OPT006_format(self):
        r=next(r for r in s.stored_records() if r['family']=='OPT_006');d=diagnose(r['reference'],r['prediction'])
        self.assertFalse(d['strict']['correct']);self.assertTrue(d['normalized']['correct']);self.assertEqual(d['classification'],'format_mismatch')
    def test_08_MEC009_faults(self):
        r=next(r for r in s.stored_records() if r['family']=='MEC_009');d=diagnose(r['reference'],r['prediction']);m=d['canonical_fault_metrics']
        self.assertFalse(d['strict']['correct']);self.assertEqual((m['true_positives'],m['false_positives'],m['false_negatives']),(2,1,1));self.assertAlmostEqual(m['f1'],2/3)
    def test_09_TMP020_temporal(self):
        r=next(r for r in s.stored_records() if r['family']=='TMP_020');d=diagnose(r['reference'],r['prediction']);m=d['temporal_metrics']
        self.assertEqual(m['ordered_claim_classifications']['frame_accuracy'],.75)
        self.assertFalse(m['ordered_claim_classifications']['ordered_exact']);self.assertEqual(m['ar_only_change_pairs_ms']['false_positives'],1)
    def test_10_missing_extra_boolean(self):
        d=diagnose({'state':True,'count':2},{'state':1,'unrelated':3})
        self.assertFalse(d['strict']['correct']);self.assertEqual(d['strict']['missing_fields'],['count']);self.assertEqual(d['strict']['unexpected_fields'],['unrelated'])
    def test_11_confirmation_required_and_unavailable(self):
        uid=self.tasks[0]['id']
        with patch.object(s.ai,'get_model_config',return_value=(None,None)),patch.object(s.ai,'predict_openai') as call:
            self.assertEqual(self.client.post('/api/ai/confirmation',json={'task_id':uid,'providers':['openai']}).status_code,400)
            self.assertEqual(self.client.post('/api/ai/evaluate/'+uid,json={'provider':'openai','authorization_token':'x','authorize_request':False}).status_code,400);call.assert_not_called()
    def test_12_authorized_mock_provider_comparison(self):
        t=self.tasks[0];received=[]
        def fake(evidence,key,model):received.append(copy.deepcopy(evidence));return json.dumps({'answer':'correct','observations':'Isolated test response'})
        with tempfile.TemporaryDirectory() as tmp,patch.object(s,'RESULTS',Path(tmp)),patch.object(s.ai,'get_model_config',side_effect=lambda p:('test-only-placeholder',p+'-test-model')),patch.object(s.ai,'predict_openai',side_effect=fake),patch.object(s.ai,'predict_gemini',side_effect=fake):
            c=self.client.post('/api/ai/confirmation',json={'task_id':t['id'],'providers':['openai','gemini']}).json()
            for provider in ['openai','gemini']:
                body={'provider':provider,'authorization_token':c['authorization_token'],'authorize_request':True}
                response=self.client.post('/api/ai/evaluate/'+t['id'],json=body);self.assertEqual(response.status_code,200);self.assertEqual(response.json()['status'],'completed')
                self.assertEqual(self.client.post('/api/ai/evaluate/'+t['id'],json=body).status_code,409)
            self.assertEqual(received[0],received[1]);self.assertEqual(set(received[0]),{'question','rules','format','timestamps','paths'})
            self.assertEqual(len((Path(tmp)/'studio_evaluations.jsonl').read_text().splitlines()),2)
    def test_13_invalid_response_and_api_error(self):
        uid=self.tasks[0]['id']
        with tempfile.TemporaryDirectory() as tmp,patch.object(s,'RESULTS',Path(tmp)),patch.object(s.ai,'get_model_config',return_value=('placeholder','mock-model')):
            for response,expected in [('not json','invalid_response'),(RuntimeError('private detail must not leak'),'api_error')]:
                c=self.client.post('/api/ai/confirmation',json={'task_id':uid,'providers':['openai']}).json()
                with patch.object(s.ai,'predict_openai',side_effect=response if isinstance(response,Exception) else None,return_value=response):
                    r=self.client.post('/api/ai/evaluate/'+uid,json={'provider':'openai','authorization_token':c['authorization_token'],'authorize_request':True}).json()
                    self.assertEqual(r['status'],expected);self.assertNotIn('private detail',json.dumps(r))
    def test_14_cross_origin_rejected(self):
        r=self.client.post('/api/ai/confirmation',headers={'Origin':'https://untrusted.example'},json={'task_id':self.tasks[0]['id'],'providers':['openai']});self.assertEqual(r.status_code,403)
    def test_15_factory_reproducibility(self):
        a=self.client.post('/api/factory/configuration',json={'seed':84101}).json();random.seed(903);random.random()
        b=self.client.post('/api/factory/configuration',json={'seed':84101}).json();c=self.client.post('/api/factory/configuration',json={'seed':84102}).json()
        self.assertEqual(a,b);self.assertNotEqual(a['configuration']['seeded_layout'],c['configuration']['seeded_layout']);self.assertEqual(a['status'],'draft_not_rendered_not_validated')
        self.assertEqual(self.client.post('/api/factory/configuration',json={'view':'imaginary'}).status_code,422)
    def test_16_protected_files_and_actual_capture_records(self):
        sys.path.insert(0,str(ROOT/'Scripts'));import ar4_spec as spec,ar4_plan as plan
        from stage7_factory import digest
        read=lambda p:json.loads(p.read_text(encoding='utf-8'))
        sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
        if (ROOT/'Dataset/publication_policy.json').exists():
            # The public release intentionally excludes private historical snapshots.
            # Check its actual retained capture bindings against the original PNGs.
            count=0
            for t in self.tasks:
                gt=read(t['ground_truth_path'])
                for rec,path in zip(gt.get('capture_records',[]),t['paths']):
                    self.assertTrue(rec['state_restored']);self.assertEqual(sha(path),rec['png']['sha256']);count+=1
            self.assertGreater(count,20)
        else:
            for f,h in read(spec.OUT/'protected_checkpoint.json').items():self.assertEqual(sha(ROOT/f),h,f)
        for name,frame in plan.FRAMES.items():
            path=spec.OUT/'records'/(frame['key']+'.json')
            if path.exists():
                r=read(path);self.assertEqual(r['definition_sha256'],digest(frame));self.assertTrue(r['state_restored']);self.assertEqual(sha(Path(r['image'])),r['png']['sha256'])
        for p,h in self.source_hashes.items():self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),h)
        for p in list((ROOT/'Scripts').glob('ar4*.py'))+[ROOT/'Scripts/finalize_ar4.py']:ast.parse(p.read_text(encoding='utf-8'))
    def test_17_AR_transform_counterfactual(self):
        sys.path.insert(0,str(ROOT/'Scripts'));import ar4_reference as ref,ar4_spec as spec,ar4_plan as plan
        if (ROOT/'Dataset/publication_policy.json').exists():
            records={r['frame_key']:r for t in self.tasks for r in json.loads(t['ground_truth_path'].read_text(encoding='utf-8')).get('capture_records',[])}
            record=lambda n:records[plan.FRAMES[n]['key']]
        else:
            record=lambda n:json.loads((spec.OUT/'records'/(plan.FRAMES[n]['key']+'.json')).read_text(encoding='utf-8'))
        v=record('i_registered')['extra']['virtual_geometry'][0];self.assertEqual(ref.fit(v)['errors'],[])
        changed=copy.deepcopy(v);changed['registration_error_cm']=20;self.assertEqual(ref.fit(changed)['errors'],['position'])
        self.assertEqual(ref.physical(record('i_none')),ref.physical(record('i_wrong')))
        self.assertNotEqual(ref.physical(record('i_registered')),ref.physical(record('i_stale')))

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(StudioTests))
    out=ROOT/'Saved/ARAssemblyGuard/Application_Integration_01';out.mkdir(parents=True,exist_ok=True)
    (out/'test_results.json').write_text(json.dumps({'tests_run':result.testsRun,'failures':[(str(t),e) for t,e in result.failures],
      'errors':[(str(t),e) for t,e in result.errors],'passed':result.wasSuccessful(),'paid_API_calls':0,'mock_outputs_written_to_production':False},indent=2),encoding='utf-8')
    sys.exit(0 if result.wasSuccessful() else 1)
