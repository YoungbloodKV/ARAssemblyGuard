"""Verify every sealed package file without executing application code."""
import hashlib,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
manifest=json.loads((root/'package_manifest.json').read_text())
errors=[]
for name,entry in manifest['files'].items():
    path=(root/name).resolve()
    if not path.is_relative_to(root) or not path.is_file():errors.append(name+': missing/unsafe');continue
    if path.stat().st_size!=entry['bytes'] or hashlib.sha256(path.read_bytes()).hexdigest()!=entry['sha256']:errors.append(name+': changed')
print(json.dumps({'files_checked':len(manifest['files']),'passed':not errors,'errors':errors},indent=2))
sys.exit(bool(errors))
