#!/usr/bin/env python3
"""Audit V3 source/evidence with optional portable verification of an extracted return."""
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).absolute().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def audit(source,evidence,portable=False):
 source=Path(source);ev=Path(evidence);sys.path.insert(0,str(source/'Tools/Benchmarks/Scripts'))
 from evidence import load_plan,make_summary,read as strict_read,rows
 baseline=read(source/'Documentation/Qualification/V3/BASELINE.json');commands=[]
 for p in sorted(ev.glob('*.json')):
  r=read(p)
  if not isinstance(r,dict) or 'requested_argv' not in r:continue
  assert r['wave']=='V3' and r['package_path']==r['source_root']+'/Tools/Benchmarks'
  assert r['lane_context']['configuration']=='release' and r['lane_context']['instrumentation']=='none'
  assert sha(ev/r['output'])==r['output_sha256'];assert (ev/r['toolchain']).is_file()
  tool_bytes=(ev/r['toolchain']).read_bytes()
  assert r['toolchain']=='toolchain-'+hashlib.sha256(tool_bytes.rstrip(b'\n')).hexdigest()+'.json'
  for phase in ['source_before','source_after']:
   mapping=read(ev/r[phase]['map']);assert hashlib.sha256(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode()).hexdigest()==r[phase]['identity_sha256']
  commands.append({'receipt':p.name,'exit_status':r['exit_status'],'output_sha256':r['output_sha256']})
 identity=read(ev/'RUN_INPUTS.json');build=read(ev/'g3-release-build.json');assert build['exit_status']==0 and sha(ev/'g3-release-build.json')==identity['build_receipt_sha256']
 for name,digest in identity['files'].items():
  assert sha(source/'Tools/Benchmarks'/name)==digest,name
  for phase in ['source_before','source_after']:assert read(ev/build[phase]['map'])['Tools/Benchmarks/'+name]==digest,(phase,name)
 for name,digest in baseline['protected_files'].items():assert sha(source/name)==digest,name
 test=read(ev/'TEST_ONLY/validation-complete/RESULT.json');assert test['status']=='passed' and test['case_count']==41 and test['performance_measurements']==test['native_benchmark_runs']==0
 tested=read(ev/'g2-validation-complete.json');assert tested['exit_status']==0
 for phase in ['source_before','source_after']:
  mapping=read(ev/tested[phase]['map'])
  for name in ['evidence.py','host_admission.py','summarize.py','test_evidence.py']:
   path='Tools/Benchmarks/Scripts/'+name;assert mapping[path]==sha(source/path)
 for case in test['cases']:
  assert case['status']=='passed';assert sha(ev/'TEST_ONLY/validation-complete'/case['case']/'command.log')==case['diagnostic_log_sha256']
  assert case['summary_created']==(case['case']=='valid-quantiles')
 valid=ev/'TEST_ONLY/validation-complete/valid-quantiles';q=next(valid.glob('QUALIFICATION-*.json'));test_summary=make_summary(q,allow_test=True);assert test_summary==read(valid/'SUMMARY.json') and test_summary['scope']=='test-only'
 plan=load_plan(ev/'FROZEN/PLAN.json');assert len(plan['eligible'])==13 and [plan[k] for k in ['expected_warmups','expected_samples','expected_rows']]==[117,780,897]
 correctness=rows(ev/'CORRECTNESS.jsonl');assert correctness[-1]['status']=='passed' and correctness[-1]['scheduled_or_raw_rows']==0 and not correctness[-1]['measurement_executed']
 assert not any('duration_nanoseconds' in r for r in correctness)
 witnesses=[r for r in correctness if r['kind']=='mismatch-witness'];assert {(r['peer'],r['fixture']) for r in witnesses}=={('Foundation','twitter.json'),('YYJSON','canada.json')}
 for r in witnesses:
  assert r['status']=='reproduced' and r['reduced_control']['same_public_pipeline'] is True
  assert r['identity']['binary_sha256']==identity['binary_sha256'] and r['identity']['options_sha256']==identity['options_sha256'] and r['identity']['source_identity_sha256']==sha(ev/'RUN_INPUTS.json')
  assert r['reduced_control']['input_sha256']==hashlib.sha256(r['reduced_control']['input_utf8'].encode()).hexdigest()
  for step in r['path']:
   if step['kind']=='member':assert step['display'].encode().hex()==step['utf8_hex'] and [f'U+{ord(c):04X}' for c in step['display']]==step['unicode_scalars']
 assert any(r['kind']=='mismatch-oracle-control' and r['status']=='passed' and r['path'][0]['utf8_hex']=='65cc81' for r in correctness)
 adverse=read(ev/'ADVERSE/RESULT.json');assert len(adverse['cases'])==6 and adverse['status']=='passed'
 for r in adverse['cases']:assert r['exit_status']==65 and not r['output_created'] and sha(ev/'ADVERSE'/r['log'])==r['log_sha256']
 calls=read(ev/'OPTIMIZED_CALLS.json');assert calls['status']=='passed' and calls['binary_sha256']==identity['binary_sha256']
 status=read(ev/'MEASUREMENT/STATUS.json');assert status['measurement_admission_attempts']==1
 if status['status']=='not-run':
  assert status['timing_rows']==0 and not any((ev/'MEASUREMENT'/name).exists() for name in ['raw.jsonl','SUMMARY.json']) and not list((ev/'MEASUREMENT').glob('QUALIFICATION-*'))
  raw_count=accepted=0;disposition='CONDITIONAL';assert read(ev/'MEASUREMENT/admission-before.json')['status']=='not-admitted'
 elif status['status']=='measured':
  qualification=ev/'MEASUREMENT'/status['qualification']['path'];summary=make_summary(qualification);assert summary==read(ev/'MEASUREMENT/SUMMARY.json') and summary['scope']=='native' and summary['sample_count']==780
  assert sha(qualification)==status['qualification']['sha256'] and sha(ev/'MEASUREMENT/SUMMARY.json')==status['summary']['sha256'];raw_count=accepted=897;disposition='GO'
 else:
  assert status['status'] in {'invalidated','validation-or-publication-failed'} and status['summary_published'] is False and not (ev/'MEASUREMENT/SUMMARY.json').exists();raw_count=sum(r.get('kind')=='raw' for r in rows(ev/'MEASUREMENT/raw.jsonl')) if (ev/'MEASUREMENT/raw.jsonl').is_file() else 0;accepted=0;disposition='CONDITIONAL'
 assert read(ev/'V1_CARRY_FORWARD.json')['new_V1_native_executions']==0
 native=[]
 if not portable:
  assert sha(Path(identity['binary']))==identity['binary_sha256']
  for name,digest in baseline['fixtures_sha256'].items():assert sha(source/'Tools/Benchmarks/Fixtures'/name)==digest
  for repository,revision in [('Swift-JSON','0dc4e1991e8320edcbc666d4f5bac1b13e181b01'),('swift-yyjson','ecccc733f4817f483f79db348f34237c39a6bcce')]:
   checkout=ev/'lanes/benchmark-release/scratch/checkouts'/repository;assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=checkout,text=True).strip()==revision;assert not subprocess.check_output(['git','status','--porcelain'],cwd=checkout);native.append({'repository':repository,'revision':revision,'clean':True})
  for line in baseline['refs'].splitlines():
   revision,reference=line.split(' ',1)
   if reference.startswith(('refs/heads/','refs/remotes/','refs/tags/')):assert subprocess.check_output(['git','rev-parse',reference],cwd=source,text=True).strip()==revision
 return {'status':'passed','disposition':disposition,'scope':'V3 benchmark evidence only; no new V1 support/safety execution','portable':portable,'native_omitted_bytes_rehashed':not portable,'commands':commands,'retained_failed_commands':sum(r['exit_status']!=0 for r in commands),'protected_files':len(baseline['protected_files']),'final_input_files':identity['files'],'binary_sha256':identity['binary_sha256'],'native_checkouts':native,'mismatch_witnesses':witnesses,'test_only_cases':41,'test_only_performance_measurements':0,'eligible_pairs':13,'excluded_pairs':2,'planned_rows':897,'observed_native_raw_rows':raw_count,'accepted_native_timing_rows':accepted,'measurement_status':status['status'],'measurement_admission_attempts':1,'V1_native_retries':0}

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--source',type=Path,default=ROOT);ap.add_argument('--evidence',type=Path,default=ROOT/'.qualification/V3');ap.add_argument('--portable',action='store_true');ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();result=audit(args.source,args.evidence,args.portable);assert not args.output.exists();args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');print(json.dumps({k:result[k] for k in ['status','disposition','test_only_cases','eligible_pairs','planned_rows','observed_native_raw_rows','accepted_native_timing_rows','measurement_status']},indent=2))
if __name__=='__main__':main()
