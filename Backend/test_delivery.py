"""Submission-specific failure and hosted budget tests, using isolated provider fixtures."""
import json,os,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock,patch
from fastapi import HTTPException
from Backend import model_evaluation as m,public_budget as budget,studio as s
from Backend.comparative_evaluation import events,append

class DeliveryTests(unittest.TestCase):
 def test_rate_limit_timeout_and_failure_have_no_accuracy(self):
    task=next(iter(s.catalog.tasks.values()));row={'id':'openai:gpt-5.4-mini','provider':'openai','model':'gpt-5.4-mini','pricing':{}}
    for name,code,expected in [('RateLimitError',429,'rate_limit'),('APITimeoutError',None,'timeout'),('ProviderError',500,'provider_failure')]:
        exc=type(name,(Exception,),{'status_code':code})('private-provider-body')
        with patch.object(m,'request_provider',side_effect=exc):record=m.run(task,row)
        self.assertEqual(record['error_category'],expected);self.assertEqual(record['status'],'api_error');self.assertNotIn('diagnostics',record);self.assertNotIn('private-provider-body',json.dumps(record))
 def test_hosted_budget_persists_caps_and_unknown_cost(self):
    task=next(iter(s.catalog.tasks.values()));row={'id':'openai:gpt-5.4-mini'}
    with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'AAG_DEPLOYMENT':'public','AAG_LIVE_MAX_REQUESTS':'1','AAG_LIVE_MAX_COST_USD':'1'}):
        studio=SimpleNamespace(RESULTS=Path(tmp),catalog=s.catalog,save_result=Mock())
        run=Mock(return_value={'estimated_cost_usd':.01,'status':'completed'})
        budget.evaluate_and_store(studio,task,row,run)
        with self.assertRaises(HTTPException):budget.evaluate_and_store(studio,task,row,run)
        self.assertEqual(run.call_count,1);self.assertEqual(studio.save_result.call_count,1)
        self.assertEqual(len(events(Path(tmp)/'hosted_budget/events.jsonl')),2)
        with patch.dict(os.environ,{'AAG_LIVE_MAX_REQUESTS':'2'}):
            append(Path(tmp)/'hosted_budget/events.jsonl',{'event':'started','request_id':'unknown'})
            with self.assertRaises(HTTPException):budget.evaluate_and_store(studio,task,row,run)
        self.assertEqual(run.call_count,1)
 def test_hosted_default_disables_spend_and_preserves_ground_truth_boundary(self):
    task=next(iter(s.catalog.tasks.values()));row={'id':'openai:gpt-5.4-mini'}
    with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'AAG_DEPLOYMENT':'public','AAG_LIVE_MAX_REQUESTS':'0','AAG_LIVE_MAX_COST_USD':'0'}):
        studio=SimpleNamespace(RESULTS=Path(tmp),catalog=s.catalog,save_result=Mock());run=Mock()
        with self.assertRaises(HTTPException):budget.evaluate_and_store(studio,task,row,run)
        run.assert_not_called()
    evidence=m.evidence({**task,'reference':'DO_NOT_SEND','ground_truth':'DO_NOT_SEND','metadata':'DO_NOT_SEND'})
    self.assertEqual(set(evidence),{'question','rules','format','timestamps','paths'});self.assertNotIn('DO_NOT_SEND',m.ai.build_prompt(evidence))
 def test_rate_limit_uses_persistent_starts_without_new_provider_call(self):
    import time
    task=next(iter(s.catalog.tasks.values()));row={'id':'openai:gpt-5.4-mini'}
    with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{'AAG_DEPLOYMENT':'public','AAG_LIVE_MAX_REQUESTS':'20','AAG_LIVE_MAX_COST_USD':'2'}):
        studio=SimpleNamespace(RESULTS=Path(tmp),catalog=s.catalog,save_result=Mock());run=Mock()
        folder=Path(tmp)/'hosted_budget';folder.mkdir();ledger=folder/'events.jsonl'
        for i in range(6):
            append(ledger,{'event':'started','request_id':str(i),'started_at_epoch':time.time()})
            append(ledger,{'event':'finished','request_id':str(i),'record':{'estimated_cost_usd':.001}})
        with self.assertRaises(HTTPException) as raised:budget.evaluate_and_store(studio,task,row,run)
        self.assertEqual(raised.exception.status_code,429);run.assert_not_called()
