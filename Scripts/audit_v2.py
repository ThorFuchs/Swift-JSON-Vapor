#!/usr/bin/env python3
"""Audit retained V2 execution, frozen benchmark inputs, and unchanged V1 boundaries."""
import argparse,collections,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).absolute().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--evidence',type=Path,default=ROOT/'.qualification/V2');ap.add_argument('--identity',default='RUN_INPUTS_POLICY.json');ap.add_argument('--correctness',default='CORRECTNESS_POLICY.jsonl');ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();ev=args.evidence;commands=[]
 for p in sorted(ev.glob('*.json')):
  r=read(p)
  if not isinstance(r,dict) or 'requested_argv' not in r:continue
  assert r['wave']=='V2' and Path(r['package_path']) in {ROOT,ROOT/'Tools/Benchmarks'}
  if Path(r['package_path'])==ROOT:
   assert r['requested_argv'][0]=='python3','Only metadata tooling used root context; no shipping native invocation'
  assert sha(ev/r['output'])==r['output_sha256'],p.name
  assert (ev/r['toolchain']).is_file()
  for phase in ['source_before','source_after']:
   m=read(ev/r[phase]['map']);assert hashlib.sha256(json.dumps(m,sort_keys=True,separators=(',',':')).encode()).hexdigest()==r[phase]['identity_sha256']
  assert r['lane_context']['instrumentation']=='none'
  commands.append({'receipt':p.name,'exit_status':r['exit_status'],'output_sha256':r['output_sha256']})
 identity=read(ev/args.identity);package=ROOT/'Tools/Benchmarks'
 for name,digest in identity['files'].items():assert sha(package/name)==digest,name
 build=next(read(p) for p in ev.glob('g2-*-build.json') if sha(p)==identity['build_receipt_sha256'])
 assert build['exit_status']==0 and build['lane_context']['configuration']=='release'
 for phase in ['source_before','source_after']:
  mapping=read(ev/build[phase]['map'])
  for name,digest in identity['files'].items():assert mapping['Tools/Benchmarks/'+name]==digest,(phase,name)
 assert sha(Path(identity['binary']))==identity['binary_sha256']
 rows=[json.loads(line) for line in (ev/args.correctness).read_text().splitlines()];assert rows[0]['mode']=='correctness' and rows[-1]['status']=='passed'
 assert rows[-1]['scheduled_or_raw_rows']==0 and not any('duration_nanoseconds' in r for r in rows)
 correctness=[r for r in rows if r['kind']=='correctness'];assert len(correctness)==15
 for lane in ['B2-S','B2-T']:
  typed=[r for r in correctness if r['lane']==lane];assert len(typed)==3 and all(r['status']=='eligible' for r in typed)
 assert len([r for r in rows if r['kind']=='resource-policy-control' and r['status']=='passed'])==1
 baseline=read(ROOT/'Documentation/Qualification/V2/BASELINE.json')
 for name,digest in baseline['protected_files'].items():assert sha(ROOT/name)==digest,name
 for line in baseline['refs'].splitlines():
  revision,ref=line.split(' ',1)
  if ref.startswith(('refs/heads/','refs/remotes/','refs/tags/')):assert subprocess.check_output(['git','rev-parse',ref],cwd=ROOT,text=True).strip()==revision,ref
 assert not subprocess.check_output(['git','diff',baseline['accepted_v1'],'--','Sources','Tests','Package.swift','Package.resolved','Examples','.github'],cwd=ROOT)
 peers=[]
 for directory,head in [('Swift-JSON','0dc4e1991e8320edcbc666d4f5bac1b13e181b01'),('swift-yyjson','ecccc733f4817f483f79db348f34237c39a6bcce')]:
  checkout=ev/'lanes/benchmark-release/scratch/checkouts'/directory
  assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=checkout,text=True).strip()==head
  assert not subprocess.check_output(['git','status','--porcelain'],cwd=checkout)
  peers.append({'peer':directory,'head':head,'status':'clean'})
 adverse=read(ev/'ADVERSE/RESULT.json');assert adverse['status']=='passed' and len(adverse['cases'])==6
 for r in adverse['cases']:assert r['exit_status']==65 and not r['output_created'] and sha(ev/'ADVERSE'/r['log'])==r['log_sha256']
 calls=read(ev/'OPTIMIZED_CALLS.json');assert calls['status']=='passed' and calls['binary_sha256']==identity['binary_sha256']
 schedule=[json.loads(line) for line in (ev/'SCHEDULE.jsonl').read_text().splitlines()];planned=[r for r in schedule if r['kind']=='schedule'];assert schedule[-1]['status']=='passed' and not any('duration_nanoseconds' in r for r in schedule)
 counts=collections.Counter((r['lane'],r['fixture'],r['peer'],r['round'],r['phase']) for r in planned)
 assert all(count==(3 if key[-1]=='warmup' else 20) for key,count in counts.items())
 for r in planned:
  eligible=[c['peer'] for c in correctness if c['lane']==r['lane'] and c['fixture']==r['fixture'] and c['status']=='eligible']
  assert r['peer']==eligible[(r['round']+r['sample']+r['order'])%len(eligible)]
 assert len(planned)==rows[-1]['eligible_work_peer_pairs']*3*23
 measurement=read(ev/'MEASUREMENT/STATUS.json');assert measurement['status']=='not-run' and measurement['timing_rows']==0
 assert not (ev/'MEASUREMENT/raw.jsonl').exists()
 assert read(ev/'CARRY_FORWARD/LEDGER.json')['new_V1_native_executions']==0
 result={'status':'passed','scope':'Evidence integrity plus executed benchmark correctness; no controlled measurement or new V1 safety/platform execution','commands':commands,'retained_failed_commands':sum(r['exit_status']!=0 for r in commands),'final_identity':args.identity,'final_binary_sha256':identity['binary_sha256'],'frozen_input_files_verified':identity['files'],'shipping_protected_files_verified':len(baseline['protected_files']),'peer_checkouts':peers,'correctness_rows':correctness,'all_correctness_row_count':len(rows),'eligible_work_peer_pairs':rows[-1]['eligible_work_peer_pairs'],'adverse_cases':6,'planned_not_executed_schedule_rows':len(planned),'measurement':measurement,'timing_rows':0,'v1_native_executions':0,'disposition':'CONDITIONAL'}
 assert not args.output.exists();args.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k] for k in ['status','retained_failed_commands','eligible_work_peer_pairs','planned_not_executed_schedule_rows','timing_rows','disposition']},indent=2))
if __name__=='__main__':main()
