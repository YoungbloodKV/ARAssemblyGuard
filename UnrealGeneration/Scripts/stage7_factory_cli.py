"""Prepare reproducible requests offline. No rendering, downloading or evaluation."""
import argparse,json
from pathlib import Path
import stage7_factory as f
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--environment',choices=list(f.CAMERAS),required=True);p.add_argument('--difficulty',type=int,choices=[1,2,3,4],required=True);p.add_argument('--seed',type=int,required=True);p.add_argument('--fault-profile',choices=['missing_module','wheel_fastener','gear_multiple','avionics_multiple']);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();request={'kind':a.environment,'difficulty':a.difficulty,'seed':a.seed,'fault_profile':a.fault_profile,'routing_style':'bundled'}
    config=f.sample(**request);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps({'request':request,'configuration':config,'configuration_sha256':f.digest(config)},indent=2))
    print(str(a.output.resolve()))
