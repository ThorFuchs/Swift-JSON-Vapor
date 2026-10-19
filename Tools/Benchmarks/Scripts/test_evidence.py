#!/usr/bin/env python3
"""Meaningful TEST_ONLY evidence mutations. Literal durations below are never benchmarks."""
import argparse,copy,json,subprocess,sys,time
from pathlib import Path
from evidence import SETTINGS,consumption,digest,encoded,expected_rows,immutable_json,load_plan,plan_from,read,ref,rows,sha,validate_raw
from host_admission import POLICY
HERE=Path(__file__).absolute().parent

def mutable_write(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():path.chmod(0o644)
 path.write_bytes(encoded(value));path.chmod(0o444)
def jsonl(path,records):
 if path.exists():path.chmod(0o644)
 path.write_bytes(b''.join(json.dumps(r,sort_keys=True,allow_nan=False).encode()+b'\n' for r in records));path.chmod(0o444)
def host(t,pid=None):
 return {'schema':3,'scope':'test-only','system':'Darwin','native_architecture':'arm64','logical_cpus':10,'host_identity':{'hostname':'TEST_ONLY','release':'TEST_ONLY'},'policy':dict(POLICY),'samples':[{'load':[0.,0.,0.],'disk_free':2000000000,'processes':{'exit_status':0,'stdout':'PID PPID %CPU %MEM ELAPSED COMMAND\n42 1 0.0 0.0 00:01 TEST_ONLY_OBSERVER\n','stderr':''}}],'power_thermal':[{'exit_status':0,'stdout':'No thermal warning level has been recorded'},{'exit_status':0,'stdout':'AC Power'}],'excluded_owned_pids':[] if pid is None else [pid],'unix_time':t,'status':'admitted','reasons':[],'label':'TEST_ONLY fabricated host evidence; never actual admission'}
def fixture(folder):
 folder.mkdir();frozen=folder/'FROZEN';frozen.mkdir();h=lambda x:digest(x.encode());identity={'binary':'TEST_ONLY-no-native-binary','binary_sha256':h('binary'),'model_sha256':h('model'),'options_sha256':h('options'),'peers':{p:'TEST_ONLY-'+p for p in ['Swift-JSON','Foundation','YYJSON']},'files':{},'toolchain':'TEST_ONLY-no-compiler'}
 # The options hash binds actual test option bytes, not a trusted-looking label.
 immutable_json(frozen/'options.json',{'TEST_ONLY':True});identity['options_sha256']=sha(frozen/'options.json');immutable_json(frozen/'identity.json',identity)
 fixed={'identity_sha256':sha(frozen/'identity.json'),'binary_sha256':identity['binary_sha256'],'model_sha256':identity['model_sha256'],'options_sha256':identity['options_sha256']}
 matrix=[];fixtures=[]
 for lane,name in [('B1','twitter.json'),('B1','citm_catalog.json'),('B1','canada.json'),('B2-S','synthetic-1024'),('B2-T','twitter.json')]:
  for peer in ['Swift-JSON','Foundation','YYJSON']:
   status='incompatible' if (lane,name,peer) in [('B1','twitter.json','Foundation'),('B1','canada.json','YYJSON')] else 'eligible';value={'checksum':'0123456789abcdef','nodes':7,'keys':3,'utf8_bytes':17}
   r={'kind':'correctness','lane':lane,'fixture':name,'fixture_sha256':h(name),'model_sha256':'none; complete DOM' if lane=='B1' else identity['model_sha256'],'peer':peer,'status':status,'observed':value}
   if lane=='B1':r['expected']=value
   matrix.append(r)
 fixtures=[{'file':name,'sha256':h(name)} for name in ['twitter.json','citm_catalog.json','canada.json']];immutable_json(frozen/'fixtures.json',{'fixtures':fixtures})
 header=dict(kind='run',mode='correctness',measurement_executed=False,run_id='TEST_ONLY_CORRECTNESS',clock='DispatchTime.uptimeNanoseconds; elapsed wall time',**fixed,**SETTINGS)
 complete=dict(kind='completion',status='passed',correctness_executed=True,measurement_executed=False,frozen_inputs_verified_after=True,eligible_work_peer_pairs=13,scheduled_or_raw_rows=0,run_id=header['run_id'],**fixed)
 jsonl(frozen/'correctness.jsonl',[header,*matrix,complete]);eligible=[{'lane':r['lane'],'fixture':r['fixture'],'fixture_sha256':r['fixture_sha256'],'model_sha256':r['model_sha256'],'peer':r['peer'],'expected':r['observed']} for r in matrix if r['status']=='eligible'];temporary={'eligible':eligible,'settings':SETTINGS,'identity':identity,'frozen':fixed};planned=expected_rows(temporary,'schedule','TEST_ONLY_SCHEDULE')
 sh=dict(header,mode='schedule',run_id='TEST_ONLY_SCHEDULE');sc=dict(complete,run_id=sh['run_id'],scheduled_or_raw_rows=len(planned));jsonl(frozen/'schedule.jsonl',[sh,*matrix,*planned,sc])
 p=plan_from(frozen/'identity.json',frozen/'correctness.jsonl',frozen/'schedule.jsonl','test-only');p['references']={k:ref(frozen/name,frozen) for k,name in [('identity','identity.json'),('correctness','correctness.jsonl'),('schedule','schedule.jsonl'),('fixtures','fixtures.json'),('options','options.json')]};immutable_json(frozen/'PLAN.json',p);load_plan(frozen/'PLAN.json')
 run='TEST_ONLY_MEASURED_SHAPE_NOT_MEASUREMENT';before=host(100.);sampling=host(102.,4242);sampling.update(run_id=run,binary_sha256=identity['binary_sha256']);after=host(110.,4242);during={'scope':'test-only','observations':[host(104.,4242)]}
 for name,r in [('before.json',before),('sampling.json',sampling),('after.json',after),('during.json',during)]:immutable_json(folder/name,r)
 expected=expected_rows(p,'raw',run)
 for r in expected:r.update(duration_nanoseconds=r['round']*10+r['sample'],observed={'checksum':'0123456789abcdef','nodes':7,'keys':3,'utf8_bytes':17})
 sampling_start={'kind':'sampling-start','run_id':run,'admission_sha256':sha(folder/'sampling.json'),'unix_time':103.}
 raw=[dict(header,mode='measure',measurement_executed=True,run_id=run),*matrix,sampling_start,*expected,dict(complete,run_id=run,measurement_executed=True,scheduled_or_raw_rows=len(expected))];jsonl(folder/'raw.jsonl',raw)
 execution={'scope':'test-only','started_unix':101.,'ended_unix':109.,'exit_status':0,'timed_out':False,'capacity_exhausted':False,'frozen_inputs_verified_before':True,'frozen_inputs_verified_after':True,'owned_pid':4242};immutable_json(folder/'execution.json',execution)
 q={'schema':3,'scope':'test-only','status':'qualified','plan':ref(frozen/'PLAN.json',folder),'raw':ref(folder/'raw.jsonl',folder),'execution':ref(folder/'execution.json',folder),'host':{k:ref(folder/name,folder) for k,name in [('before','before.json'),('sampling','sampling.json'),('during','during.json'),('after','after.json')]},'run_id':run,'frozen':fixed,'raw_rows':len(expected),'completion_sha256':digest(encoded(raw[-1]))}
 return p,raw,q

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();need_namespace='TEST_ONLY' in args.output.parts
 if not need_namespace:raise SystemExit('Output must be in explicit TEST_ONLY namespace')
 args.output.mkdir(parents=True);records=[]
 cases=['valid-quantiles','missing-qualification','not-run-qualification','invalidated-qualification','failed-execution','missing-whole-group','duplicate-plus-missing','mixed-run','mixed-source','mixed-binary','mixed-options','mixed-model','mixed-fixture','mixed-peer','unplanned-peer','invalid-round','invalid-order','invalid-sequence','invalid-phase','wrong-settings','wrong-consumption','missing-completion','completion-count','completion-identity','altered-raw-hash','negative-duration','bool-duration','float-duration','nonfinite-json','truncated-jsonl','duplicate-json-member','writable-qualification','missing-host-during','busy-host-during','stale-sampling','wrong-qualification-completion','missing-source-group','unmarked-test-only','mixed-host','source-completion-identity','failed-gate-record']
 for case in cases:
  folder=args.output/case;p,raw,q=fixture(folder);indices=[i for i,r in enumerate(raw) if r['kind']=='raw'];i=indices[0];rewrite=True
  if case=='missing-whole-group':raw=[r for r in raw if not(r['kind']=='raw' and r['lane']=='B2-S')]
  elif case=='duplicate-plus-missing':raw[indices[13]]=copy.deepcopy(raw[i])
  elif case.startswith('mixed-') and case!='mixed-host':
   key={'mixed-run':'run_id','mixed-source':'source_identity_sha256','mixed-binary':'binary_sha256','mixed-options':'options_sha256','mixed-model':'model_sha256','mixed-fixture':'fixture_sha256','mixed-peer':'peer_identity'}[case];raw[i][key]='TEST_ONLY_DIFFERENT'
  elif case=='unplanned-peer':raw[i]['peer']='TEST_ONLY_UNKNOWN'
  elif case=='invalid-round':raw[i]['round']=99
  elif case=='invalid-order':raw[i]['order']=99
  elif case=='invalid-sequence':raw[i]['sequence']=1
  elif case=='invalid-phase':raw[i]['phase']='TEST_ONLY_NOT_SAMPLE'
  elif case=='wrong-settings':raw[0]['samples_per_peer_per_round']=19
  elif case=='wrong-consumption':raw[i]['observed']['nodes']+=1
  elif case=='missing-completion':raw.pop()
  elif case=='completion-count':raw[-1]['scheduled_or_raw_rows']-=1
  elif case=='completion-identity':raw[-1]['run_id']='TEST_ONLY_WRONG'
  elif case=='negative-duration':raw[i]['duration_nanoseconds']=-1
  elif case=='bool-duration':raw[i]['duration_nanoseconds']=True
  elif case=='float-duration':raw[i]['duration_nanoseconds']=1.0
  elif case=='not-run-qualification':q['status']='not-run'
  elif case=='invalidated-qualification':q['status']='invalidated'
  elif case=='failed-execution':x=read(folder/'execution.json');x['exit_status']=1;mutable_write(folder/'execution.json',x);q['execution']=ref(folder/'execution.json',folder)
  elif case in ['missing-host-during','busy-host-during']:
   x=read(folder/'during.json')
   if case=='missing-host-during':x['observations']=[]
   else:x['observations'][0]['samples'][0]['load']=[100.,100.,100.]
   mutable_write(folder/'during.json',x);q['host']['during']=ref(folder/'during.json',folder)
  elif case=='stale-sampling':raw[next(n for n,r in enumerate(raw) if r['kind']=='sampling-start')]['unix_time']=200.
  elif case=='mixed-host':
   x=read(folder/'after.json');x['host_identity']['hostname']='OTHER_TEST_ONLY';mutable_write(folder/'after.json',x);q['host']['after']=ref(folder/'after.json',folder)
  elif case=='wrong-qualification-completion':q['completion_sha256']='0'*64
  elif case in ['missing-source-group','source-completion-identity','failed-gate-record']:
   f=folder/'FROZEN/correctness.jsonl';cr=rows(f);
   if case=='missing-source-group':cr=[r for r in cr if not(r['kind']=='correctness' and r['lane']=='B2-S')]
   elif case=='source-completion-identity':cr[-1]['run_id']='OTHER_TEST_ONLY'
   else:cr[1]['status']='failed'
   jsonl(f,cr)
   plan=read(folder/'FROZEN/PLAN.json');plan['references']['correctness']=ref(f,f.parent);mutable_write(folder/'FROZEN/PLAN.json',plan);q['plan']=ref(folder/'FROZEN/PLAN.json',folder)
  jsonl(folder/'raw.jsonl',raw)
  if case=='nonfinite-json':
   path=folder/'raw.jsonl';data=path.read_bytes().replace(b'"duration_nanoseconds": 0',b'"duration_nanoseconds": NaN',1);path.chmod(0o644);path.write_bytes(data);path.chmod(0o444)
  elif case=='truncated-jsonl':path=folder/'raw.jsonl';data=path.read_bytes()[:-7];path.chmod(0o644);path.write_bytes(data);path.chmod(0o444)
  elif case=='duplicate-json-member':path=folder/'raw.jsonl';data=path.read_bytes().replace(b'"duration_nanoseconds": 0',b'"duration_nanoseconds": 0, "duration_nanoseconds": 0',1);path.chmod(0o644);path.write_bytes(data);path.chmod(0o444)
  # Rebind every malformed/mixed case except deliberate byte tampering, so tests
  # reach semantic validation instead of being rejected only by an old hash.
  if case!='altered-raw-hash':q['raw']=ref(folder/'raw.jsonl',folder)
  else:
   path=folder/'raw.jsonl';path.chmod(0o644);path.write_bytes(path.read_bytes()+b' ');path.chmod(0o444)
  qp=folder/('QUALIFICATION-'+digest(encoded(q))+'.json');immutable_json(qp,q)
  if case=='writable-qualification':qp.chmod(0o644)
  out=folder/'SUMMARY.json';argv=[sys.executable,str(HERE/'summarize.py'),str(folder/'raw.jsonl'),'--output',str(out)]
  if case!='missing-qualification':argv+=['--qualification',str(qp)]
  if case!='unmarked-test-only':argv+=['--test-only']
  process=subprocess.run(argv,capture_output=True,text=True,timeout=30);(folder/'command.log').write_text(process.stdout+process.stderr)
  if case=='valid-quantiles':
   assert process.returncode==0 and out.is_file(),process.stderr
   summary=read(out);assert summary['scope']=='test-only' and summary['status']=='TEST-ONLY-SUMMARY-NOT-MEASUREMENT' and summary['sample_count']==780 and summary['warmup_count']==117
   assert len(summary['rows'])==13
   for r in summary['rows']:assert [r[k] for k in ['p50_nanoseconds','p90_nanoseconds','q25_nanoseconds','q75_nanoseconds','min_nanoseconds','max_nanoseconds']]==[19,33,12,27,0,39],r
  else:assert process.returncode!=0 and not out.exists(),(case,process.returncode,process.stdout,process.stderr)
  records.append({'case':case,'status':'passed','argv':argv,'exit_status':process.returncode,'summary_created':out.exists(),'diagnostic_log_sha256':sha(folder/'command.log'),'scope':'TEST_ONLY synthetic integrity/quantile fixture; zero native runs or performance measurements'})
 immutable_json(args.output/'RESULT.json',{'status':'passed','scope':'TEST_ONLY','performance_measurements':0,'native_benchmark_runs':0,'case_count':len(records),'cases':records});print(json.dumps({'status':'passed','test_only_cases':len(records),'performance_measurements':0},indent=2))
if __name__=='__main__':main()
