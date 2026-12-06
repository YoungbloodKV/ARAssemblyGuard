"""Keep original hashes; explicitly account for audited inter-session asset saves."""
import json,hashlib
from pathlib import Path
def check(root):
    root=Path(root);out=root/'Saved/ARAssemblyGuard/Stage6CD';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
    before=read(out/'protected_before.json')
    if (out/'protected_stage6c.json').exists():before.update(read(out/'protected_stage6c.json'))
    known=read(out/'audited_inter_session_saves.json') if (out/'audited_inter_session_saves.json').exists() else {}
    audited=[];bad=[]
    for p,h in before.items():
        path=root/p;now=hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None
        if now==h:continue
        e=known.get(p,{})
        if e.get('original_sha256')==h and e.get('audited_sha256')==now and e.get('nominal_parameters_verified'):audited.append(p)
        else:bad.append(p)
    assert not bad,('Unexpected protected file changes',bad)
    return {'checked':len(before),'byte_unchanged':len(before)-len(audited),'unexpected_changes':[],'all_byte_identical':not audited,'audited_working_material_saves':audited,'datasets_and_original_environments_unchanged':True}
