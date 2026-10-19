#!/usr/bin/env python3
"""Strict, content-bound benchmark evidence. Test-only evidence never becomes measurement."""
import collections,hashlib,json,math,os,stat,tempfile
from pathlib import Path

class EvidenceError(ValueError): pass
def need(condition,message):
 if not condition:raise EvidenceError(message)
def digest(data):return hashlib.sha256(data).hexdigest()
def sha(path):return digest(Path(path).read_bytes())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pairs(items):
 out={}
 for k,v in items:
  need(k not in out,'Duplicate JSON member: '+k);out[k]=v
 return out
def constant(value):raise EvidenceError('Nonfinite JSON constant: '+value)
def decode(data):
 try:return json.loads(data,object_pairs_hook=pairs,parse_constant=constant)
 except (UnicodeError,json.JSONDecodeError) as e:raise EvidenceError('Malformed JSON: '+str(e)) from e
def read(path):return decode(Path(path).read_bytes())
def rows(path):
 data=Path(path).read_bytes();need(data and len(data)<=32*1024*1024 and data.endswith(b'\n'),'Truncated/empty/oversized JSONL')
 result=[]
 for line in data.splitlines():
  need(line.strip(),'Blank JSONL record');r=decode(line);need(type(r) is dict and type(r.get('kind')) is str,'Wrong JSONL record type');result.append(r)
 return result
def immutable_json(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);data=encoded(value)
 fd,name=tempfile.mkstemp(prefix='.pending-',dir=path.parent)
 try:
  with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
  os.chmod(name,0o444);os.link(name,path)
 finally:os.unlink(name)
 return digest(data)
def freeze_copy(source,target):
 target=Path(target);need(not target.exists(),'Frozen target exists');data=Path(source).read_bytes();target.write_bytes(data);target.chmod(0o444)
def ref(path,parent):return {'path':os.path.relpath(path,parent),'sha256':sha(path)}
def referenced(parent,item):
 need(type(item) is dict and set(item)=={'path','sha256'},'Reference schema')
 need(type(item['path']) is str and not Path(item['path']).is_absolute(),'Expected relative evidence reference')
 path=Path(parent)/item['path'];need(path.is_file() and not path.is_symlink(),'Missing or symbolic evidence file: '+str(path))
 need(sha(path)==item['sha256'],'Referenced hash changed: '+str(path));need(path.stat().st_mode & 0o222==0,'Evidence is writable: '+str(path));return path
SETTINGS={'rounds':3,'warmups_per_peer_per_round':3,'samples_per_peer_per_round':20}
PEERS=['Swift-JSON','Foundation','YYJSON']
def consumption(v):
 need(type(v) is dict and set(v)=={'checksum','nodes','keys','utf8_bytes'},'Full Consumption schema')
 need(type(v['checksum']) is str and len(v['checksum'])==16 and all(c in '0123456789abcdef' for c in v['checksum']),'Consumption checksum type')
 for key in ['nodes','keys','utf8_bytes']:need(type(v[key]) is int and 0<=v[key]<2**64,'Consumption count type')
 return v
def plan_from(identity_path,correctness_path,schedule_path,scope):
 identity=read(identity_path);cr=rows(correctness_path);sc=rows(schedule_path);need(scope in {'native','test-only'},'Scope')
 fixed={'identity_sha256':sha(identity_path),'binary_sha256':identity['binary_sha256'],'model_sha256':identity['model_sha256'],'options_sha256':identity['options_sha256']}
 for records,mode in [(cr,'correctness'),(sc,'schedule')]:
  h,c=records[0],records[-1];need(h['kind']=='run' and h['mode']==mode and h['measurement_executed'] is False,'Nonmeasurement source header')
  need(all(h.get(k)==v for k,v in fixed.items()),'Source header identity mismatch');need(all(type(h.get(k)) is int and h[k]==v for k,v in SETTINGS.items()),'Unexpected source settings')
  need(c.get('kind')=='completion' and c.get('status')=='passed' and c.get('measurement_executed') is False and c.get('frozen_inputs_verified_after') is True,'Incomplete frozen source')
  need(c.get('run_id')==h.get('run_id') and all(c.get(k)==v for k,v in fixed.items()),'Frozen source completion identity')
  need(not any(r.get('status')=='failed' or r.get('kind')=='terminal-error' for r in records),'Failed gate record in frozen input')
  need(not any('duration_nanoseconds' in r for r in records),'Timing in correctness/schedule input')
 gate=[r for r in cr[1:-1]];matrix=[r for r in gate if r['kind']=='correctness'];need(len(matrix)==15,'Complete 15-pair eligibility matrix required')
 expected_keys={(lane,fixture,peer) for lane,fixture in [('B1','twitter.json'),('B1','citm_catalog.json'),('B1','canada.json'),('B2-S','synthetic-1024'),('B2-T','twitter.json')] for peer in PEERS}
 need({(r['lane'],r['fixture'],r['peer']) for r in matrix}==expected_keys,'Unexpected/missing eligibility group')
 result=[]
 for r in matrix:
  need(r['status'] in {'eligible','incompatible'},'Unexpected eligibility outcome')
  if r['status']=='eligible':
   value=consumption(r['observed']);need(r.get('expected',value)==value,'Eligible consumed expectation differs')
   result.append({'lane':r['lane'],'fixture':r['fixture'],'peer':r['peer'],'fixture_sha256':r['fixture_sha256'],'model_sha256':r.get('model_sha256','none; complete DOM'),'expected':value})
 need(len(result)==13,'Changed eligible matrix requires explicit review')
 need(cr[-1]['eligible_work_peer_pairs']==sc[-1]['eligible_work_peer_pairs']==13,'Eligibility completion count')
 plan={'schema':3,'scope':scope,'settings':dict(SETTINGS),'identity':identity,'frozen':fixed,'clock':cr[0]['clock'],'matrix':matrix,'eligible':result,'gate_records':gate}
 expected=expected_rows(plan,'schedule',sc[0]['run_id']);actual=[r for r in sc if r['kind']=='schedule']
 need(actual==expected,'Actual frozen schedule differs from derived tuples/identities')
 need(sc[-1]['scheduled_or_raw_rows']==len(expected) and cr[-1]['scheduled_or_raw_rows']==0,'Schedule/correctness completion count')
 need([r for r in sc[1:-1] if r['kind']!='schedule']==gate,'Schedule gating differs from frozen correctness')
 plan['expected_rows']=len(expected);plan['expected_warmups']=sum(r['phase']=='warmup' for r in expected);plan['expected_samples']=sum(r['phase']=='sample' for r in expected)
 plan['expected_tuple_sha256']=digest(encoded([{k:v for k,v in r.items() if k!='run_id'} for r in expected]));return plan

def expected_rows(plan,kind,run_id):
 result=[];eligible=plan['eligible'];groups=sorted({r['lane']+':'+r['fixture'] for r in eligible});s=plan['settings'];identity=plan['identity']
 for round_id in range(s['rounds']):
  for phase,count in [('warmup',s['warmups_per_peer_per_round']),('sample',s['samples_per_peer_per_round'])]:
   for sample in range(count):
    for group in groups:
     group_rows=[r for r in eligible if r['lane']+':'+r['fixture']==group]
     for order in range(len(group_rows)):
      work=group_rows[(round_id+sample+order)%len(group_rows)]
      result.append({'kind':kind,'status':'planned-not-executed' if kind=='schedule' else 'eligible','run_id':run_id,'round':round_id,'phase':phase,'sample':sample,'order':order,'sequence':len(result),'lane':work['lane'],'fixture':work['fixture'],'fixture_sha256':work['fixture_sha256'],'model_sha256':work['model_sha256'],'options_sha256':identity['options_sha256'],'binary_sha256':identity['binary_sha256'],'source_identity_sha256':plan['frozen']['identity_sha256'],'peer':work['peer'],'peer_identity':identity['peers'][work['peer']],'work_units':1,'unit':'nanoseconds wall-clock'})
 return result

def load_plan(path):
 path=Path(path);need(path.stat().st_mode & 0o222==0,'Plan must be immutable');p=read(path);need(p.get('schema')==3,'Plan schema')
 refs=p['references'];need(set(refs)=={'identity','correctness','schedule','fixtures','options'},'Frozen plan reference set')
 files={k:referenced(path.parent,v) for k,v in refs.items()};expected=plan_from(files['identity'],files['correctness'],files['schedule'],p['scope'])
 need({k:v for k,v in p.items() if k!='references'}==expected,'Frozen plan content differs from bound source data')
 need(sha(files['options'])==p['identity']['options_sha256'],'Options identity')
 fixtures=read(files['fixtures']);need(len(fixtures['fixtures'])==3,'Fixture identity count')
 for row in p['eligible']:
  if row['fixture']!='synthetic-1024':need(next(r['sha256'] for r in fixtures['fixtures'] if r['file']==row['fixture'])==row['fixture_sha256'],'Fixture pair identity')
 return p

def validate_raw(raw_path,plan,sampling_hash=None):
 records=rows(raw_path);h,c=records[0],records[-1];need(h['kind']=='run' and h.get('mode')=='measure' and h.get('measurement_executed') is True,'Not a measured run')
 run=h.get('run_id');need(type(run) is str and bool(run),'Run identity')
 need(all(h.get(k)==v for k,v in plan['frozen'].items()),'Run header frozen identity')
 need(all(type(h.get(k)) is int and h[k]==v for k,v in plan['settings'].items()),'Unexpected measured settings')
 need(h.get('clock')==plan['clock'],'Clock mismatch')
 need(c.get('kind')=='completion' and c.get('status')=='passed' and c.get('measurement_executed') is True and c.get('correctness_executed') is True and c.get('frozen_inputs_verified_after') is True,'Missing/failed completion')
 need(c.get('run_id')==run and all(c.get(k)==v for k,v in plan['frozen'].items()),'Completion run/input identities')
 need(c.get('eligible_work_peer_pairs')==len(plan['eligible']) and type(c.get('scheduled_or_raw_rows')) is int and c['scheduled_or_raw_rows']==plan['expected_rows'],'Completion count')
 prefix=plan['gate_records'];need(records[1:1+len(prefix)]==prefix,'Native gate/eligibility records differ from frozen correctness')
 position=1+len(prefix);start=records[position];need(start.get('kind')=='sampling-start' and start.get('run_id')==run,'Missing sampling boundary')
 need(sampling_hash is None or start.get('admission_sha256')==sampling_hash,'Sampling admission hash mismatch')
 need(type(start.get('unix_time')) in {int,float} and math.isfinite(start['unix_time']),'Sampling time')
 actual=records[position+1:-1];expected=expected_rows(plan,'raw',run);need(len(actual)==len(expected),'Missing/extra raw rows or entire group')
 observations={(r['lane'],r['fixture'],r['peer']):r['expected'] for r in plan['eligible']}
 for row,target in zip(actual,expected):
  need(set(row)==set(target)|{'duration_nanoseconds','observed'},'Unexpected/incomplete raw fields')
  for k,v in target.items():
   need(type(row[k]) is type(v) and row[k]==v,'Tuple/sequence/identity mismatch: '+k)
  duration=row['duration_nanoseconds'];need(type(duration) is int and 0<=duration<2**64,'Invalid duration (requires UInt64; zero allowed at clock resolution)')
  need(consumption(row['observed'])==observations[(row['lane'],row['fixture'],row['peer'])],'Full consumed output differs')
 return {'records':records,'raw_rows':actual,'run_id':run,'completion_sha256':digest(encoded(c)),'sampling_unix':start['unix_time']}

def verify_qualification(qualification_path,raw_path=None,allow_test=False):
 from host_admission import assess
 qp=Path(qualification_path);qh=sha(qp);need(qp.name=='QUALIFICATION-'+qh+'.json' and qp.stat().st_mode & 0o222==0,'Qualification must be immutable and content-addressed')
 q=read(qp);need(q.get('schema')==3 and q.get('status')=='qualified','Run not successfully qualified')
 plan_path=referenced(qp.parent,q['plan']);plan=load_plan(plan_path);scope=plan['scope'];need(q.get('scope')==scope,'Qualification scope mismatch');need(scope=='native' or allow_test and 'TEST_ONLY' in qp.parts,'Test-only fixture requires explicit test namespace/flag')
 rp=referenced(qp.parent,q['raw']);need(raw_path is None or Path(raw_path).resolve()==rp.resolve(),'Raw argument differs from qualification')
 execution=read(referenced(qp.parent,q['execution']));need(execution.get('exit_status')==0 and execution.get('timed_out') is False and execution.get('capacity_exhausted') is False,'Failed/bounded native execution')
 need(execution.get('frozen_inputs_verified_before') is True and execution.get('frozen_inputs_verified_after') is True,'Unverified live native inputs')
 need(0<=execution['ended_unix']-execution['started_unix']<=180,'Execution runtime bound')
 host={k:read(referenced(qp.parent,v)) for k,v in q['host'].items()};need(set(host)=={'before','sampling','during','after'},'Missing host stage')
 reports=[host['before'],host['sampling'],*host['during']['observations'],host['after']];need(host['during']['observations'],'No during-run host observations')
 pid=execution['owned_pid'];need(type(pid) is int and pid>0,'Owned process identity')
 for report in reports:
  need(report.get('status')=='admitted' and not assess(report),'Invalidated/unqualified host condition')
  need(report.get('scope')==scope,'Host evidence scope differs')
  need(report.get('host_identity')==reports[0].get('host_identity') and type(report.get('host_identity')) is dict and report['host_identity'],'Mixed/missing host identity')
  need(report['logical_cpus']==reports[0]['logical_cpus'],'Mixed host CPU count')
  need(report['excluded_owned_pids'] in [[],[pid]],'Unexpected competing-process exclusions')
 need(host['before']['excluded_owned_pids']==[],'Pre-admission excluded other work')
 need(host['before']['unix_time']<=execution['started_unix'] and execution['started_unix']-host['before']['unix_time']<60,'Stale before admission')
 detail=validate_raw(rp,plan,q['host']['sampling']['sha256']);need(q['run_id']==detail['run_id'] and q['frozen']==plan['frozen'],'Qualification identity mismatch')
 need(q['completion_sha256']==detail['completion_sha256'] and q['raw_rows']==plan['expected_rows'],'Qualification completion/count')
 need(0<=detail['sampling_unix']-host['sampling']['unix_time']<60,'Admission stale at actual timing start')
 need(host['sampling'].get('run_id')==detail['run_id'] and host['sampling'].get('binary_sha256')==plan['identity']['binary_sha256'],'Sampling approval identity')
 need(execution['started_unix']<=host['sampling']['unix_time']<=detail['sampling_unix']<=execution['ended_unix']<=host['after']['unix_time'],'Host/execution ordering')
 for report in host['during']['observations']:need(host['sampling']['unix_time']<=report['unix_time']<=host['after']['unix_time'],'During observation time range')
 return q,plan,detail,qp,qh

def make_summary(qualification_path,raw_path=None,allow_test=False):
 q,p,d,qp,qh=verify_qualification(qualification_path,raw_path,allow_test);groups=collections.defaultdict(list)
 for r in d['raw_rows']:groups[(r['lane'],r['fixture'],r['peer'])].append(r)
 result=[]
 for key,records in sorted(groups.items()):
  values=sorted(r['duration_nanoseconds'] for r in records if r['phase']=='sample');warmups=sum(r['phase']=='warmup' for r in records);quantile=lambda x:values[math.ceil(x*len(values))-1]
  result.append({'lane':key[0],'fixture':key[1],'peer':key[2],'samples':len(values),'warmups':warmups,'p50_nanoseconds':quantile(.5),'p90_nanoseconds':quantile(.9),'q25_nanoseconds':quantile(.25),'q75_nanoseconds':quantile(.75),'min_nanoseconds':min(values),'max_nanoseconds':max(values),'outliers_removed':0})
 return {'schema':3,'status':'measured-summary' if p['scope']=='native' else 'TEST-ONLY-SUMMARY-NOT-MEASUREMENT','scope':p['scope'],'run_id':d['run_id'],'raw_sha256':q['raw']['sha256'],'qualification_sha256':qh,'plan_sha256':q['plan']['sha256'],'frozen':p['frozen'],'settings':p['settings'],'host_evidence':q['host'],'expected_rows':p['expected_rows'],'sample_count':p['expected_samples'],'warmup_count':p['expected_warmups'],'quantile_rule':'nearest-rank sorted[ceil(p*n)-1], no interpolation','clock_resolution':'Integer monotonic nanoseconds; zero retained if clock returns equal readings. Precision is not a claim of 1ns hardware accuracy.','unit':'elapsed wall-clock nanoseconds','rows':result,'no_CPU_allocations_HTTP_or_historical_inference':True}
