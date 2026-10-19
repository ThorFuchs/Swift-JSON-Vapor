#!/usr/bin/env python3
"""One bounded attempt. Immutable qualification precedes summary; final publication follows both."""
import argparse,json,os,signal,subprocess,sys,time,threading
from pathlib import Path
from evidence import EvidenceError,encoded,immutable_json,load_plan,need,read,ref,sha,validate_raw,verify_qualification
from host_admission import observe
ROOT=Path(__file__).absolute().parents[1]
def live_inputs(plan):
 identity=plan['identity']
 for name,digest in identity['files'].items():need(sha(ROOT/name)==digest,'Changed source input: '+name)
 need(sha(Path(identity['binary']))==identity['binary_sha256'],'Changed native binary')
 fixtures=read(ROOT/'Fixtures/IDENTITIES.json')
 import hashlib
 for r in fixtures['fixtures']:
  data=(ROOT/'Fixtures'/r['file']).read_bytes();need(len(data)==r['size_bytes'] and hashlib.sha256(data).hexdigest()==r['sha256'] and hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==r['git_blob_sha1'],'Changed fixture: '+r['file'])

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--plan',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();args.output.mkdir(parents=True);out=args.output.absolute();plan_path=args.plan.absolute();plan=load_plan(plan_path);need(plan['scope']=='native','Native runner refuses test-only plan');live_inputs(plan)
 before=out/'admission-before.json';pre=observe(count=3);immutable_json(before,pre)
 if pre['status']!='admitted':
  immutable_json(out/'STATUS.json',{'schema':3,'scope':'native','status':'not-run','reasons':pre['reasons'],'timing_rows':0,'plan':ref(plan_path,out),'before':ref(before,out),'measurement_admission_attempts':1});print('MEASUREMENT NOT-RUN: host not admitted');return 0
 identity=plan['identity'];raw=out/'raw.jsonl';ready=out/'sampling-ready.json';approval=out/'sampling-admission.json'
 argv=[identity['binary'],'--mode','measure','--root',str(ROOT),'--fixtures',str(ROOT/'Fixtures'),'--identity',str(plan_path.parent/'identity.json'),'--output',str(raw),'--admission',str(before),'--sampling-ready',str(ready),'--sampling-admission',str(approval)]
 observations=[];reasons=[];started=time.time();sampling=None;timed_out=False;capacity_exhausted=False;signals=[]
 with (out/'process.log').open('xb') as log:
  process=subprocess.Popen(argv,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
  deadline_event=threading.Event();kill_lock=threading.Lock()
  def stop_owned():
   with kill_lock:
    if process.poll() is None:
     try:os.killpg(process.pid,signal.SIGTERM);signals.append('SIGTERM to owned benchmark process group')
     except ProcessLookupError:pass
  def deadline():deadline_event.set();stop_owned()
  timer=threading.Timer(180,deadline);timer.daemon=True;timer.start()
  try:
   while process.poll() is None:
    now=time.time()
    if now-started>=180:timed_out=True;reasons.append('Owned native runtime exceeded 180 seconds')
    if ready.exists() and sampling is None:
     boundary=read(ready);need(boundary['binary_sha256']==identity['binary_sha256'] and boundary['identity_sha256']==plan['frozen']['identity_sha256'],'Native sampling readiness identity')
     sampling=observe(owned_pid=process.pid);sampling.update(run_id=boundary['run_id'],binary_sha256=identity['binary_sha256']);immutable_json(approval,sampling)
     if sampling['status']!='admitted':reasons+=['Sampling boundary: '+r for r in sampling['reasons']]
    elif sampling is not None:
     report=observe(owned_pid=process.pid);observations.append(report)
     if report['status']!='admitted':reasons+=['During run: '+r for r in report['reasons']]
     if any(s['disk_free']<1000000000 for s in report['samples']):capacity_exhausted=True
    else:
     # Before timing, the same capacity floor remains active while correctness runs.
     import shutil
     if shutil.disk_usage('.').free<1000000000:capacity_exhausted=True;reasons.append('Capacity fell below measurement reserve before sampling')
    if reasons:
     if process.poll() is None:
      os.killpg(process.pid,signal.SIGTERM);signals.append('SIGTERM to owned benchmark process group')
      try:process.wait(timeout=5)
      except subprocess.TimeoutExpired:os.killpg(process.pid,signal.SIGKILL);signals.append('SIGKILL to owned benchmark process group');process.wait()
     break
    time.sleep(.25)
  except Exception as e:
   reasons.append('Observer/control failure '+type(e).__name__+': '+str(e))
  finally:
   timer.cancel()
   if reasons or deadline_event.is_set():stop_owned()
   try:code=process.wait(timeout=5)
   except subprocess.TimeoutExpired:
    with kill_lock:
     if process.poll() is None:
      try:os.killpg(process.pid,signal.SIGKILL);signals.append('SIGKILL to owned benchmark process group')
      except ProcessLookupError:pass
    code=process.wait()
   if deadline_event.is_set():timed_out=True;reasons.append('Owned native runtime exceeded 180 seconds')

 ended=time.time();after=out/'admission-after.json';post=observe(owned_pid=process.pid,count=3);immutable_json(after,post);during=out/'during.json';immutable_json(during,{'scope':'native','observations':observations})
 if code!=0:reasons.append('Native exit status '+str(code))
 if not sampling or sampling['status']!='admitted':reasons.append('No successful fresh sampling approval')
 if not observations:reasons.append('No during-sampling observations')
 if post['status']!='admitted':reasons+=['After run: '+r for r in post['reasons']]
 execution={'schema':3,'scope':'native','argv':argv,'owned_pid':process.pid,'started_unix':started,'ended_unix':ended,'exit_status':code,'timed_out':timed_out,'capacity_exhausted':capacity_exhausted,'signals':signals,'frozen_inputs_verified_before':True,'frozen_inputs_verified_after':False}
 try:live_inputs(plan);execution['frozen_inputs_verified_after']=True
 except (EvidenceError,OSError) as e:reasons.append(type(e).__name__+': '+str(e))
 immutable_json(out/'execution.json',execution)
 if raw.exists():raw.chmod(0o444)
 base={'schema':3,'scope':'native','measurement_admission_attempts':1,'plan':ref(plan_path,out),'execution':ref(out/'execution.json',out),'raw':ref(raw,out) if raw.exists() else None,'reasons':sorted(set(reasons))}
 if reasons:
  immutable_json(out/'STATUS.json',dict(base,status='invalidated',summary_published=False));print('MEASUREMENT INVALIDATED: '+json.dumps(reasons));return 1
 try:
  detail=validate_raw(raw,plan,sha(approval))
  qualification={'schema':3,'scope':'native','status':'qualified','plan':ref(plan_path,out),'raw':ref(raw,out),'execution':ref(out/'execution.json',out),'host':{'before':ref(before,out),'sampling':ref(approval,out),'during':ref(during,out),'after':ref(after,out)},'run_id':detail['run_id'],'frozen':plan['frozen'],'raw_rows':plan['expected_rows'],'completion_sha256':detail['completion_sha256']}
  from evidence import digest
  qpath=out/('QUALIFICATION-'+digest(encoded(qualification))+'.json');immutable_json(qpath,qualification);verify_qualification(qpath)
  result=subprocess.run([sys.executable,str(ROOT/'Scripts/summarize.py'),str(raw),'--qualification',str(qpath),'--output',str(out/'SUMMARY.json')],capture_output=True,text=True,timeout=30)
  immutable_json(out/'summary-command.json',{'argv':result.args,'exit_status':result.returncode,'stdout':result.stdout,'stderr':result.stderr});need(result.returncode==0 and (out/'SUMMARY.json').is_file(),'Summary publication failed')
  immutable_json(out/'STATUS.json',dict(base,status='measured',qualification=ref(qpath,out),summary=ref(out/'SUMMARY.json',out),raw_rows=plan['expected_rows'],samples=plan['expected_samples'],warmups=plan['expected_warmups'],summary_published=True));print('MEASUREMENT VALIDATED AND SUMMARIZED');return 0
 except (EvidenceError,OSError,KeyError,TypeError,ValueError,subprocess.TimeoutExpired) as e:
  immutable_json(out/'STATUS.json',dict(base,status='validation-or-publication-failed',summary_published=False,error={'type':type(e).__name__,'reason':str(e)}));print('MEASUREMENT REJECTED: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
