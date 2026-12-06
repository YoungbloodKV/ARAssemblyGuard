from Backend.dataset_contract import EXPECTED_TASKS,EXPECTED_THUMBNAILS
"""Gallery metadata and thumbnail preservation tests; no model calls."""
import copy,json,unittest
from fastapi.testclient import TestClient
from Backend import studio as s
from Backend.gallery import display,CAPABILITY_LABELS
from Backend.catalog import sha

class GalleryTests(unittest.TestCase):
 def test_gallery_has_every_validated_task_only(self):
    rows=TestClient(s.app).get('/api/gallery').json()
    self.assertEqual(len(rows),EXPECTED_TASKS);self.assertEqual({r['id'] for r in rows},set(s.catalog.tasks))
    for r in rows:
        original=s.catalog.public(s.catalog.get(r['id']))
        self.assertEqual({k:r[k] for k in original},original)
        self.assertFalse(set(r)&{'reference','physical_state','virtual_state','seed','difficulty','ground_truth'})
        self.assertLessEqual(len(r['display_title']),86)
 def test_unrecorded_and_verified_classification(self):
    for task in s.catalog.tasks.values():
        p=s.catalog.public(task);d=display(p)
        if p['environment'] is None:self.assertEqual(d['environment_label'],'Environment unrecorded')
        if p['capability'] is None:self.assertIsNone(d['capability_label'])
    self.assertEqual(CAPABILITY_LABELS['fault_free'],CAPABILITY_LABELS['multi_fault'])
    self.assertEqual(CAPABILITY_LABELS['missing_modules'],CAPABILITY_LABELS['connection'])
 def test_display_never_reads_reference(self):
    p=s.catalog.public(next(iter(s.catalog.tasks.values())));a=display(p)
    poisoned={**p,'reference':{'answer':'secret answer'},'metadata':{'difficulty':'extreme'},'error_category':'missing'}
    self.assertEqual(a,display(poisoned))
 def test_thumbnail_sources_and_files(self):
    manifest=json.loads((s.ROOT/'Frontend/studio/public/thumbnail_manifest.json').read_text())
    self.assertEqual(manifest['tasks_count'],EXPECTED_TASKS);self.assertEqual(manifest['unique_thumbnails'],EXPECTED_THUMBNAILS)
    for uid,row in manifest['tasks'].items():
        source=s.catalog.get(uid)['paths'][row.get('view_index',0)];self.assertEqual(row['source_sha256'],sha(source))
        name=row['url'].split('/')[-1];thumbnail=s.ROOT/'Frontend/studio/public/thumbnails'/name
        self.assertTrue(thumbnail.read_bytes().startswith(b'\xff\xd8'));self.assertEqual(sha(thumbnail),manifest['files'][name]['sha256'])
        response=TestClient(s.app).get(row['url']);self.assertEqual(response.status_code,200);self.assertEqual(response.content,thumbnail.read_bytes())
    self.assertLess(manifest['bytes'],3_000_000)
 def test_titles_and_selected_views_are_presentation_only(self):
    rows=TestClient(s.app).get('/api/gallery').json()
    self.assertEqual(len({r['display_title'] for r in rows}),EXPECTED_TASKS)
    self.assertTrue(all(len(r['display_title'])<64 and '…' not in r['display_title'] for r in rows))
    for r in rows:
        t=s.catalog.get(r['id']);self.assertEqual(r['question'],t['question'])
        self.assertTrue(0<=r['thumbnail_view_index']<len(t['paths']))
    self.assertEqual(sum(r['thumbnail_view_index']>0 for r in rows),20)
 def test_preserved_real_gemini_result(self):
    records=[r for r in s.history()['records'] if r['model']=='gemini-3.8-flash' and r['source']=='actual_model_evaluation']
    self.assertGreaterEqual(len(records),1)
    self.assertTrue(any(r['diagnostics']['strict']['correct'] and r['diagnostics']['strict']['field_accuracy']==1 for r in records))

if __name__=='__main__':unittest.main()
