#!/usr/bin/env python3
"""Bounded read-only measurement admission. Never stops processes or waits for quiet."""
import argparse,datetime,json,os,platform,shutil,subprocess,time
from pathlib import Path

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();assert not args.output.exists()
 samples=[]
 for i in range(3):
  p=subprocess.run(['ps','-axo','pid,ppid,pcpu,pmem,etime,comm'],capture_output=True,text=True,timeout=15)
  samples.append({'load':os.getloadavg(),'disk_free':shutil.disk_usage('.').free,'processes':{'argv':p.args,'exit_status':p.returncode,'stdout':p.stdout,'stderr':p.stderr}})
  if i<2:time.sleep(1)
 probes=[]
 for argv in [['pmset','-g','therm'],['pmset','-g','batt']]:
  p=subprocess.run(argv,capture_output=True,text=True,timeout=15);probes.append({'argv':argv,'exit_status':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
 cpus=os.cpu_count();reasons=[]
 if platform.system()!='Darwin' or platform.machine()!='arm64':reasons.append('This host admission recipe is qualified only for the supplied Mac ARM64; Linux remains unavailable')
 if any(max(s['load'])>cpus*0.25 for s in samples):reasons.append('Load exceeds conservative quarter-capacity quiet-host threshold')
 if any(s['disk_free']<1000000000 for s in samples):reasons.append('Less than 1GB free measurement reserve')
 if any(s['processes']['exit_status']!=0 for s in samples):reasons.append('Process observations unavailable')
 if any(p['exit_status']!=0 for p in probes):reasons.append('Power/thermal observations unavailable')
 if 'AC Power' not in probes[1]['stdout']:reasons.append('Not on AC power')
 if any('No thermal warning' not in p['stdout'] for p in probes[:1]):reasons.append('Thermal condition not established')
 for sample in samples:
  for line in sample['processes']['stdout'].splitlines()[1:]:
   fields=line.split(maxsplit=5)
   if len(fields)==6 and int(fields[0]) not in {os.getpid(),os.getppid()} and float(fields[2])>20:reasons.append('Competing process exceeds 20% CPU');break
 report={'status':'not-admitted' if reasons else 'admitted','unix_time':time.time(),'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'native_architecture':platform.machine(),'logical_cpus':cpus,'samples':samples,'power_thermal':probes,'reasons':sorted(set(reasons)),'scope':'No timings collected; no processes stopped or infrastructure changed. Decision expires after 60 seconds; no indefinite quiet wait.'}
 args.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:report[k] for k in ['status','time_utc','reasons']},indent=2))
if __name__=='__main__':main()
