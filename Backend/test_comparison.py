"""Isolated model fixtures only. Never sends requests or alters real evaluation records."""
import copy
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient
from Backend import studio as s, model_evaluation as m, comparative_evaluation as c
from Backend.presentation import demo_steps

ENV={'OPENAI_API_KEY':'isolated-test-key','OPENAI_MODELS':'gpt-5.4-mini,gpt-5.4', 'GEMINI_API_KEY':'isolated-test-key',
     'GEMINI_MODELS':'gemini-3.8-flash','AAG_DEPLOYMENT':'local','AAG_OPERATOR_TOKEN':''}
IDS=['openai:gpt-5.4-mini','gemini:gemini-3.8-flash']


def response(ev, row, max_output_tokens=2000):
    usage={'input_tokens':1000,'output_tokens':200,'input_tokens_details':{'cached_tokens':100}} if row['provider']=='openai' else {'prompt_token_count':1000,'candidates_token_count':150,'thoughts_token_count':50,'cached_content_token_count':100}
    return {'raw_prediction':'{"fixture_answer":true}', 'usage':usage, 'complete':True, 'provider_status':'completed'}


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.task=next(t for t in s.catalog.tasks.values() if t['timestamps'])
        cls.plan=c.build(s.catalog,IDS)
    def setUp(self):
        self.env=patch.dict(os.environ,ENV,clear=True);self.env.start()
        self.addCleanup(self.env.stop)
        self.client=TestClient(s.app)
    def test_01_explicit_multiple_models_and_no_credentials(self):
        data=self.client.get('/api/ai/models').json()
        self.assertEqual(sum(r['selectable'] for r in data),3)
        self.assertNotIn('isolated-test-key',json.dumps(data))
        self.assertTrue(all(not r['account_access_verified'] for r in data))
        with patch.dict(os.environ,{'OPENAI_MODELS':'unknown-model'}):
            r=next(r for r in m.models() if r['model']=='unknown-model')
            self.assertEqual(r['availability'],'model_unverified');self.assertFalse(r['selectable'])
    def test_02_unconfigured_and_hosted_controls(self):
        with patch.dict(os.environ,{'OPENAI_API_KEY':'','GEMINI_API_KEY':''}):
            self.assertFalse(any(r['selectable'] for r in m.models()))
            self.assertEqual(self.client.post('/api/ai/confirmation/models',json={'task_id':self.task['id'],'models':IDS}).status_code,400)
        with patch.dict(os.environ,{'AAG_DEPLOYMENT':'public'}):
            self.assertFalse(any(r['selectable'] for r in m.models()))
            self.assertEqual(self.client.post('/api/ai/confirmation/models',json={'task_id':self.task['id'],'models':IDS}).status_code,403)
    def test_03_three_independent_models_same_evidence_single_use(self):
        ids=IDS+['openai:gpt-5.4'];received=[]
        def fixture(ev,row,cap):received.append((copy.deepcopy(ev),row['id']));return response(ev,row,cap)
        with tempfile.TemporaryDirectory() as tmp,patch.object(s,'RESULTS',Path(tmp)),patch.object(m,'request_provider',side_effect=fixture):
            token=self.client.post('/api/ai/confirmation/models',json={'task_id':self.task['id'],'models':ids}).json()['authorization_token']
            for mid in ids:
                body={'model_id':mid,'authorization_token':token,'authorize_request':True}
                r=self.client.post('/api/ai/evaluate-model/'+self.task['id'],json=body)
                self.assertEqual(r.status_code,200);self.assertIsNotNone(r.json()['estimated_cost_usd']);self.assertNotIn('reference',r.json())
                self.assertEqual(self.client.post('/api/ai/evaluate-model/'+self.task['id'],json=body).status_code,409)
            self.assertEqual(len(received),3)
            self.assertEqual(received[0][0],received[1][0]);self.assertEqual(received[1][0],received[2][0])
            self.assertEqual(set(received[0][0]),{'question','rules','format','timestamps','paths'})
            self.assertEqual(len(s.stored_records()),3)
    def test_04_unauthorized_and_changed_evidence(self):
        r=self.client.post('/api/ai/evaluate-model/'+self.task['id'],json={'model_id':IDS[0],'authorization_token':'none'})
        self.assertEqual(r.status_code,400)
        token=self.client.post('/api/ai/confirmation/models',json={'task_id':self.task['id'],'models':IDS}).json()['authorization_token']
        with patch.object(m,'fingerprint',return_value='changed'):
            self.assertEqual(self.client.post('/api/ai/evaluate-model/'+self.task['id'],json={'model_id':IDS[0],'authorization_token':token,'authorize_request':True}).status_code,409)
    def test_05_usage_prices_cached_and_reasoning(self):
        row=m.resolve(IDS[0]);self.assertAlmostEqual(m.usage_cost('openai',response({},row)['usage'],row['pricing']),.0015825)
        row=m.resolve(IDS[1]);self.assertAlmostEqual(m.usage_cost('gemini',response({},row)['usage'],row['pricing']),.0014325)
        self.assertIsNone(m.usage_cost('gemini',{},row['pricing']))
        self.assertIsNone(m.usage_cost('openai',{'input_tokens':3,'output_tokens':2,'input_tokens_details':{'cached_tokens':5}},row['pricing']))
    def test_06_incomplete_and_failure_not_scored_as_success(self):
        with patch.object(m,'request_provider',return_value={'raw_prediction':json.dumps(self.task['reference']),'usage':None,'complete':False}):
            r=m.run(self.task,m.resolve(IDS[0]));self.assertEqual(r['status'],'incomplete_response');self.assertNotIn('diagnostics',r)
        with patch.object(m,'request_provider',side_effect=RuntimeError('secret-not-for-logs')):
            r=m.run(self.task,m.resolve(IDS[0]));self.assertEqual(r['status'],'api_error');self.assertNotIn('secret-not-for-logs',json.dumps(r))
    def test_07_sdk_wire_evidence_and_options(self):
        from google.genai import types
        from openai.types.responses import ResponseUsage
        openai=MagicMock();gemini=MagicMock()
        openai.responses.create.return_value=SimpleNamespace(output_text='{}',usage=ResponseUsage(input_tokens=5,output_tokens=2,total_tokens=7,input_tokens_details={'cached_tokens':0,'cache_write_tokens':0},output_tokens_details={'reasoning_tokens':0}),id='fixture',model='gpt-5.4-mini',status='completed')
        gemini.models.generate_content.return_value=types.GenerateContentResponse(candidates=[types.Candidate(content=types.Content(parts=[types.Part(text='{}')]),finish_reason='STOP')],usage_metadata=types.GenerateContentResponseUsageMetadata(prompt_token_count=5,candidates_token_count=2,total_token_count=7),response_id='fixture',model_version='gemini-3.8-flash')
        with patch('openai.OpenAI') as oc,patch('google.genai.Client') as gc:
            oc.return_value.__enter__.return_value=openai;gc.return_value.__enter__.return_value=gemini
            for mid in IDS:m.request_provider(m.evidence(self.task),m.resolve(mid))
            oa=openai.responses.create.call_args.kwargs;ga=gemini.models.generate_content.call_args.kwargs
            self.assertEqual(oa['input'][0]['content'][0]['text'],ga['contents'][0])
            for i,path in enumerate(self.task['paths']):
                import base64
                self.assertEqual(oa['input'][0]['content'][1+i*2]['text'],ga['contents'][1+i*2])
                self.assertEqual(base64.b64decode(oa['input'][0]['content'][2+i*2]['image_url'].split(',',1)[1]),ga['contents'][2+i*2].inline_data.data)
                self.assertEqual(ga['contents'][2+i*2].inline_data.data,path.read_bytes())
            self.assertEqual(oc.call_args.kwargs['max_retries'],0);self.assertEqual(gc.call_args.kwargs['http_options'].retry_options.attempts,1)
            self.assertEqual(oa['service_tier'],'default');self.assertEqual(ga['config'].thinking_config.thinking_level.value,'LOW')
    def test_08_balanced_plan_preserves_manifest_and_separate_proof(self):
        self.assertEqual(self.plan,c.build(s.catalog,IDS));c.check_plan(self.plan,s.catalog)
        self.assertEqual(self.plan['requests'],82);self.assertEqual(len(self.plan['tasks']),41)
        self.assertEqual(self.plan['tasks'][-1]['scope'],'demonstration_only')
        self.assertEqual(sum(r['scope']=='balanced_40' for r in self.plan['tasks']),40)
        self.assertTrue(self.plan['shared_image_groups'])
    def test_09_execution_requires_approval_and_caps(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(m,'request_provider') as call:
            for kw in [{},{'authorize_paid':True},{'authorize_paid':True,'max_requests':83,'max_cost_usd':2}]:
                with self.assertRaises(ValueError):c.execute(self.plan,s.catalog,tmp,**kw)
            call.assert_not_called()
    def test_10_resume_skips_finished_and_obeys_cumulative_cap(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(m,'request_provider',side_effect=response) as call:
            a=c.execute(self.plan,s.catalog,tmp,authorize_paid=True,max_requests=2,max_cost_usd=2)
            b=c.execute(self.plan,s.catalog,tmp,authorize_paid=True,max_requests=2,max_cost_usd=2)
            d=c.execute(self.plan,s.catalog,tmp,authorize_paid=True,max_requests=4,max_cost_usd=2)
            self.assertEqual((a['issued_total'],b['issued_total'],d['issued_total']),(2,2,4));self.assertEqual(call.call_count,4)
            report=c.report(self.plan,tmp);self.assertEqual(report['per_model'][IDS[0]]['attempted'],2)
            self.assertEqual(report['demonstration'][IDS[0]]['attempted'],0)
    def test_11_unknown_inflight_never_retried(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(m,'request_provider') as call:
            c.append(Path(tmp)/'events.jsonl',{'event':'started','request_id':'uncertain'})
            with self.assertRaisesRegex(ValueError,'unknown outcome'):c.execute(self.plan,s.catalog,tmp,authorize_paid=True,max_requests=2,max_cost_usd=2)
            call.assert_not_called()
    def test_12_budget_reserve_stops_before_request(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(m,'request_provider') as call:
            result=c.execute(self.plan,s.catalog,tmp,authorize_paid=True,max_requests=2,max_cost_usd=.00001)
            self.assertEqual(result['issued_total'],0);call.assert_not_called()
    def test_13_unknown_cost_stops_and_resume_refuses(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(m,'request_provider',return_value={'raw_prediction':'{}','usage':None,'complete':True}) as call:
            result=c.execute(self.plan,s.catalog,tmp,authorize_paid=True,max_requests=2,max_cost_usd=2)
            self.assertEqual(result['stop'],'unknown_cost')
            with self.assertRaisesRegex(ValueError,'Unknown prior'):c.execute(self.plan,s.catalog,tmp,authorize_paid=True,max_requests=2,max_cost_usd=2)
            self.assertEqual(call.call_count,1)
    def test_14_changed_plan_and_partial_ledger_rejected(self):
        bad=copy.deepcopy(self.plan);bad['max_output_tokens']=500
        with self.assertRaises(ValueError):c.check_plan(bad,s.catalog)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'events.jsonl';path.write_text('{"event":')
            with self.assertRaises(ValueError):c.events(path)
    def test_15_no_results_are_not_accuracy(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=c.report(self.plan,tmp);self.assertEqual(r['status'],'awaiting_authorized_execution')
            self.assertIsNone(r['per_model'][IDS[0]]['strict_accuracy_of_attempted'])
    def test_16_demo_adds_proof_only_after_genuine_record(self):
        historic=s.history();self.assertEqual(len(demo_steps(s.catalog,historic)['steps']),9)
        proof=next(t for t in s.catalog.tasks.values() if t['stage']=='GEN')
        fake={'resolved_task_id':proof['id'],'source':'fixture','status':'completed'}
        self.assertNotEqual(demo_steps(s.catalog,{'records':[fake]})['steps'][0]['task_id'],proof['id'])
        actual={**fake,'source':'actual_model_evaluation'}
        result=demo_steps(s.catalog,{'records':[actual]});self.assertEqual(len(result['steps']),9);self.assertEqual(result['steps'][0]['task_id'],proof['id'])


if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(ComparisonTests);result=unittest.TextTestRunner(verbosity=2).run(suite)
    (s.ROOT/'Reports/comparison_tests_02.json').write_text(json.dumps({'tests':result.testsRun,'passed':result.wasSuccessful(),'paid_calls':0,'fixtures':'isolated temporary output; SDK methods mocked','failures':[(str(a),b) for a,b in result.failures+result.errors]},indent=2),encoding='utf-8')
    sys.exit(0 if result.wasSuccessful() else 1)
