#!/usr/bin/env python3
"""Freeze actual successful correctness and schedule into an immutable expected run plan."""
import argparse,json
from pathlib import Path
from evidence import freeze_copy,immutable_json,load_plan,plan_from,ref
ROOT=Path(__file__).absolute().parents[1]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--identity',type=Path,required=True);ap.add_argument('--correctness',type=Path,required=True);ap.add_argument('--schedule',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();args.output.mkdir(parents=True)
 sources={'identity':args.identity,'correctness':args.correctness,'schedule':args.schedule,'fixtures':ROOT/'Fixtures/IDENTITIES.json','options':ROOT/'OPTIONS.json'};names={'identity':'identity.json','correctness':'correctness.jsonl','schedule':'schedule.jsonl','fixtures':'fixtures.json','options':'options.json'}
 for key,path in sources.items():freeze_copy(path,args.output/names[key])
 files={key:args.output/name for key,name in names.items()};p=plan_from(files['identity'],files['correctness'],files['schedule'],'native');p['references']={key:ref(path,args.output) for key,path in files.items()};immutable_json(args.output/'PLAN.json',p);load_plan(args.output/'PLAN.json');print(json.dumps({'status':'passed','eligible_pairs':len(p['eligible']),'expected_rows':p['expected_rows'],'warmups':p['expected_warmups'],'samples':p['expected_samples']},indent=2))
if __name__=='__main__':main()
