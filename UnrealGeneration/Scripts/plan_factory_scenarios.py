"""Offline CLI: --seed 73001 --count 32 --output <plan.json>."""
import argparse,json
from pathlib import Path
import stage7_planner
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seed',type=int,required=True);p.add_argument('--count',type=int,default=32);p.add_argument('--difficulty',type=int,choices=[1,2,3,4],default=3);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();x=stage7_planner.plan(a.seed,a.count,a.difficulty);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(x,indent=2));print(str(a.output.resolve()))
