"""Bounded edits supporting both the private and licensed public distribution."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
for name in ['test_studio.py','test_modes.py','test_submission.py','test_gallery.py','test_deployment.py']:
    p=ROOT/'Backend'/name;s=p.read_text(encoding='utf-8-sig')
    if 'from Backend.dataset_contract import' not in s:
        s='from Backend.dataset_contract import EXPECTED_TASKS,EXPECTED_THUMBNAILS\n'+re.sub(r'\b138\b','EXPECTED_TASKS',s)
        s=s.replace("{'tasks':137}","{'tasks':EXPECTED_TASKS-1}").replace("manifest['unique_thumbnails'],120","manifest['unique_thumbnails'],EXPECTED_THUMBNAILS")
        p.write_text(s,encoding='utf-8')
p=ROOT/'Frontend/studio/src/TaskWorkspace.tsx';s=p.read_text(encoding='utf-8')
if 'Select all compatible' not in s:
    s=s.replace('<div className="model-cards">','<div className="model-choice-actions"><button disabled={busy||!models.some(m=>m.selectable)} onClick={()=>setChosen(models.filter(m=>m.selectable).slice(0,4).map(m=>m.id))}>Select all compatible</button><button disabled={busy||!chosen.length} onClick={()=>setChosen([])}>Clear selection</button></div><div className="model-cards">')
    p.write_text(s,encoding='utf-8')
for name in ['docker_smoke.py','check_public.py']:
    p=ROOT/'Deployment'/name;s=p.read_text()
    # Scripts are directly runnable from any working directory.
    marker='from pathlib import Path\n'
    if 'EXPECTED_TASKS' not in s:
        s=s.replace(marker,marker+"import sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom Backend.dataset_contract import EXPECTED_TASKS,EXPECTED_CHECKS\n")
        s=re.sub(r'\b138\b','EXPECTED_TASKS',s);s=re.sub(r'\b302\b','EXPECTED_CHECKS',s)
        p.write_text(s,encoding='utf-8')
