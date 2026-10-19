#!/usr/bin/env python3
"""Bounded Mac observation with unchanged thresholds and explicit owned-PID exclusion."""
import argparse,datetime,json,math,os,platform,shutil,subprocess,time
from pathlib import Path
POLICY={'max_load_per_cpu':.25,'minimum_free_bytes':1000000000,'max_competing_cpu_percent':20,'native_system':'Darwin','native_architecture':'arm64'}
def probe(argv):
 try:
  p=subprocess.run(argv,capture_output=True,text=True,timeout=5);return {'argv':argv,'exit_status':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
 except (OSError,subprocess.TimeoutExpired) as e:return {'argv':argv,'exit_status':None,'stdout':'','stderr':type(e).__name__+': '+str(e)}
def assess(report):
 reasons=[]
 if report.get('policy')!=POLICY:reasons.append('Admission policy differs')
 if report.get('system')!='Darwin' or report.get('native_architecture')!='arm64':reasons.append('Supplied Mac native host prerequisite absent')
 cpus=report.get('logical_cpus');cpus=cpus if type(cpus) is int and cpus>0 else 0
 if not cpus:reasons.append('CPU identity unavailable')
 samples=report.get('samples',[])
 if not samples:reasons.append('Missing host samples')
 for sample in samples:
  load=sample.get('load',[])
  if len(load)!=3 or any(type(x) not in {int,float} or not math.isfinite(x) or x<0 for x in load) or max(load)>cpus*.25:reasons.append('Load exceeds conservative quarter-capacity quiet-host threshold')
  if type(sample.get('disk_free')) is not int or sample['disk_free']<1000000000:reasons.append('Less than 1GB free measurement reserve')
  processes=sample.get('processes',{})
  if processes.get('exit_status')!=0:reasons.append('Process observations unavailable')
  lines=processes.get('stdout','').splitlines()
  if not lines:reasons.append('Process observations empty')
  for line in lines[1:]:
   fields=line.split(maxsplit=5)
   try:
    if len(fields)!=6:raise ValueError('process row')
    pid=int(fields[0]);cpu=float(fields[2])
    if not math.isfinite(cpu) or cpu<0:raise ValueError('CPU percent')
    if pid not in report.get('excluded_owned_pids',[]) and cpu>20:reasons.append('Competing process exceeds 20% CPU')
   except ValueError:reasons.append('Malformed process observation')
 probes=report.get('power_thermal',[])
 if len(probes)!=2 or any(p.get('exit_status')!=0 for p in probes):reasons.append('Power/thermal observations unavailable')
 else:
  if 'No thermal warning' not in probes[0]['stdout']:reasons.append('Thermal condition not established')
  if 'AC Power' not in probes[1]['stdout']:reasons.append('Not on AC power')
 return sorted(set(reasons))
def observe(owned_pid=None,count=1,scope='native'):
 samples=[]
 for i in range(count):
  samples.append({'unix_time':time.time(),'load':os.getloadavg(),'disk_free':shutil.disk_usage('.').free,'processes':probe(['ps','-axo','pid,ppid,pcpu,pmem,etime,comm'])})
  if i+1<count:time.sleep(1)
 report={'schema':3,'scope':scope,'system':platform.system(),'native_architecture':platform.machine(),'logical_cpus':os.cpu_count(),'host_identity':{'hostname':platform.node(),'release':platform.release()},'policy':dict(POLICY),'samples':samples,'power_thermal':[probe(['pmset','-g','therm']),probe(['pmset','-g','batt'])],'excluded_owned_pids':[] if owned_pid is None else [owned_pid],'unix_time':time.time(),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope_note':'Only actual owned benchmark PID can be excluded; no other project, observer or controller exemption. No processes stopped or quiet-wait loop.'}
 report['reasons']=assess(report);report['status']='not-admitted' if report['reasons'] else 'admitted';return report

def main():
 from evidence import immutable_json
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();report=observe(count=3);immutable_json(args.output,report);print(json.dumps({k:report[k] for k in ['status','time_utc','reasons']},indent=2))
if __name__=='__main__':main()
