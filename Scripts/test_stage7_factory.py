"""Meaningful offline contract tests for generation, state-derived answers and resume."""
import unittest,copy,json,tempfile,pathlib,hashlib
import stage7_factory as f,stage7_planner as planner,stage7_cache as cache,stage7_reference as ref,stage7_review_tools as v
class FactoryTests(unittest.TestCase):
    def test_seed_replay_and_global_rng_independence(self):
        import random
        a=planner.plan(73011,8);random.seed(999);[random.random() for _ in range(100)];self.assertEqual(a,planner.plan(73011,8))
    def test_different_seeds_change_real_parameters(self):
        a=f.sample('avionics',4,41,routing_style='bundled',fault_profile='avionics_multiple');b=f.sample('avionics',4,42,routing_style='bundled',fault_profile='avionics_multiple')
        for k in ['racks','decorative_cables','foreground_shift','lighting','camera','routing_slack_cm']:self.assertNotEqual(a[k],b[k],k)
        choices={f.digest(f.sample('gear',3,n,fault_profile='wheel_fastener')['sampled_faults']) for n in range(30)};self.assertEqual(len(choices),4)
    def test_planner_balance_and_pending_validation(self):
        p=planner.plan(73001,32);self.assertFalse(p['automatic_publication']);self.assertIn('pending',p['validation_status'])
        self.assertEqual({k:sum(j['request']['kind']==k for j in p['jobs']) for k in f.CAMERAS},{k:8 for k in f.CAMERAS})
        self.assertEqual(len({j['frame_key'] for j in p['jobs']}),32)
    def test_profile_environment_validation(self):
        with self.assertRaises(ValueError):f.sample('aviation',3,1,fault_profile='gear_multiple')
        with self.assertRaises(ValueError):planner.plan(1,0)
    def test_reference_uses_observed_presence(self):
        t=f.TASKS[3];r=v.record('i_ghost_refined');answer=ref.calculate(t,[r])['reference_answer'];self.assertEqual(answer['missing_components'],['A07'])
        r=copy.deepcopy(r);r['physical_state']['parts']['A07']['present']=True
        self.assertEqual(ref.calculate(t,[r])['reference_answer']['missing_components'],[])
    def test_gauge_reference_detects_inconsistent_readback(self):
        t=f.TASKS[19];r=v.record('v_gauges');r=copy.deepcopy(r);r['physical_state']['gauges']['G2']['reading']=250
        with self.assertRaises(AssertionError):ref.calculate(t,[r])
    def test_layer_options_do_not_mutate_equipment_configuration(self):
        a=f.sample('gear',4,22,fault_profile='gear_multiple');b=f.sample('gear',4,22,fault_profile='gear_multiple',layers={'2':False,'3':False,'4':False})
        self.assertEqual(a['equipment'],b['equipment'])
    def test_cached_resume_rejects_partial_and_corrupt_records(self):
        with tempfile.TemporaryDirectory(dir=v.OUT) as tmp:
            p=pathlib.Path(tmp);im=p/'image.png';record=p/'record.json';im.write_bytes(b'capture');frame={'seed':1}
            good={'definition_sha256':f.digest(frame),'state_restored':True,'png':{'sha256':hashlib.sha256(im.read_bytes()).hexdigest()}}
            record.write_text(json.dumps(good));self.assertTrue(cache.valid(frame,record,im));self.assertFalse(cache.valid({'seed':2},record,im))
            im.write_bytes(b'corrupt');self.assertFalse(cache.valid(frame,record,im));record.write_text('{');self.assertFalse(cache.valid(frame,record,im))
    def test_review_binding_rejects_question_changes(self):
        t=copy.deepcopy(f.TASKS[17]);rs=v.records(t);ans=ref.calculate(t,rs)['reference_answer'];a=v.bindings(t,rs,ans);t['question']+=' altered';self.assertNotEqual(a,v.bindings(t,rs,ans))
if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(FactoryTests);result=unittest.TextTestRunner(verbosity=2).run(suite)
    v.write(v.OUT/'offline_test_results.json',{'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'passed':result.wasSuccessful()})
    raise SystemExit(0 if result.wasSuccessful() else 1)
