"""Corrupt or incomplete checkpoint records are rerendered, not accepted."""
import json,hashlib
from pathlib import Path
import stage7_factory as f
def valid(frame,record_path,image_path):
    try:
        r=json.loads(Path(record_path).read_text(encoding='utf-8-sig'));p=Path(image_path)
        return r['definition_sha256']==f.digest(frame) and r['state_restored'] is True and r['png']['sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
    except (OSError,ValueError,KeyError,TypeError):return False
