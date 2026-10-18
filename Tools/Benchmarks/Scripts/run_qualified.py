#!/usr/bin/env python3
"""Admit one measured run, monitor load, and retain all output; never stop other processes."""
import argparse,hashlib,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).absolute().parents[1]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--identity',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();args.output.mkdir(parents=True)
 pre=args.output/'admission-before.json'
 subprocess.run([sys.executable,str(ROOT/'Scripts/host_admission.py'),'--output',str(pre)],check=True)
 admission=json.loads(pre.read_text())
 if admission['status']!='admitted':
  (args.output/'STATUS.json').write_text(json.dumps({'status':'not-run','reason':admission['reasons'],'timing_rows':0},indent=2)+'\n');print('MEASUREMENT NOT-RUN: host not admitted');return
 identity=json.loads(args.identity.read_text());raw=args.output/'raw.jsonl'
 argv=[identity['binary'],'--mode','measure','--root',str(ROOT),'--fixtures',str(ROOT/'Fixtures'),'--identity',str(args.identity.absolute()),'--output',str(raw.absolute()),'--admission',str(pre.absolute())]
 samples=[]
 with (args.output/'process.log').open('wb') as log:
  p=subprocess.Popen(argv,stdout=log,stderr=subprocess.STDOUT)
  while p.poll() is None:
   samples.append({'unix_time':time.time(),'load':os.getloadavg()});time.sleep(1)
 post=args.output/'admission-after.json';subprocess.run([sys.executable,str(ROOT/'Scripts/host_admission.py'),'--output',str(post)],check=True)
 reasons=[]
 if p.returncode:reasons.append('Native run failed; preserve all rows')
 if any(max(s['load'])>os.cpu_count()*.25 for s in samples):reasons.append('Host load crossed quiet threshold during run')
 if json.loads(post.read_text())['status']!='admitted':reasons.append('Post-run host not admitted')
 status={'status':'invalidated' if reasons else 'measured','argv':argv,'exit_status':p.returncode,'load_samples':samples,'reasons':reasons,'raw_sha256':hashlib.sha256(raw.read_bytes()).hexdigest() if raw.exists() else None,'scope':'All raw failures retained; no summary or ratio from invalidated data'}
 (args.output/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
 if not reasons:subprocess.run([sys.executable,str(ROOT/'Scripts/summarize.py'),str(raw),'--output',str(args.output/'SUMMARY.json')],check=True)
 else:raise SystemExit(1)
if __name__=='__main__':main()
