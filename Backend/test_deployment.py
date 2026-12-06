from Backend.dataset_contract import EXPECTED_TASKS,EXPECTED_THUMBNAILS
"""Offline deployment contract checks. These are not Docker execution claims."""
import json,unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from Backend import studio as s
from Backend.healthcheck import verify

class DeploymentTests(unittest.TestCase):
 def test_readiness_rejects_incomplete_catalog(self):
    health=s.health();self.assertTrue(verify(health))
    for update in [{'tasks':0},{'tasks':EXPECTED_TASKS-1},{'warnings':['invalid import']},{'status':'starting'},{'application':'other'}]:
        self.assertFalse(verify({**health,**update}))
 def test_gallery_uses_built_manifest_without_public_directory(self):
    from pathlib import Path
    actual=Path.exists
    def exists(p):return False if 'Frontend/studio/public' in p.as_posix() else actual(p)
    with patch.object(Path,'exists',exists):rows=TestClient(s.app).get('/api/gallery').json()
    self.assertEqual(len(rows),EXPECTED_TASKS);self.assertTrue(all(r['thumbnail_url'].startswith('/thumbnails/') for r in rows))
    self.assertEqual(TestClient(s.app).get(rows[0]['thumbnail_url']).headers['content-type'],'image/jpeg')
 def test_original_history_cohorts_remain_separate(self):
    history=s.history();self.assertEqual(len(history['records']),7)
    self.assertEqual(history['per_model']['gpt-5.4-mini']['runs'],6)
    self.assertEqual(history['per_model']['gemini-3.8-flash']['runs'],1)
 def test_public_assets_do_not_expose_filesystem(self):
    c=TestClient(s.app)
    notices=c.get('/api/notices');self.assertEqual(notices.status_code,200);self.assertIn('Myall1',notices.text);self.assertIn('CC BY 4.0',notices.text)
    for route in ['/Results/ai_evaluations.jsonl','/.env','/Deployment/cloud.env.example']:
        self.assertEqual(c.get(route).status_code,404)

if __name__=='__main__':unittest.main()
