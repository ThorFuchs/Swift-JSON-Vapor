#!/usr/bin/env python3
"""Run immutable-input rejection cases under an OS network-deny sandbox; retain exact outcomes."""
import argparse,hashlib,json,platform,shutil,subprocess,tempfile
from pathlib import Path
ROOT=Path(__file__).absolute().parents[1]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--identity',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();args.output.mkdir(parents=True)
 identity=json.loads(args.identity.read_text());binary=identity['binary'];records=[]
 assert platform.system()=='Darwin' and Path('/usr/bin/sandbox-exec').is_file(),'Network-deny witness needs the qualified Mac sandbox'
 for name in ['missing','truncated','same-size-tamper','wrong-commit','wrong-recorded-sha','changed-source-identity']:
  with tempfile.TemporaryDirectory(prefix='bench-input-negative-') as temporary:
   folder=Path(temporary);fixtures=folder/'Fixtures';shutil.copytree(ROOT/'Fixtures',fixtures)
   path=fixtures/'twitter.json'
   if name=='missing':path.unlink()
   elif name=='truncated':path.write_bytes(path.read_bytes()[:-1])
   elif name=='same-size-tamper':data=bytearray(path.read_bytes());data[-2]^=1;path.write_bytes(data)
   elif name in ['wrong-commit','wrong-recorded-sha']:
    manifest=fixtures/'VERIFIED.json';r=json.loads(manifest.read_text())
    if name=='wrong-commit':r['commit']='0'*40
    else:r['fixtures'][0]['sha256']='0'*64
    manifest.write_text(json.dumps(r))
   run_identity=args.identity.absolute()
   if name=='changed-source-identity':
    r=dict(identity);r['files']=dict(r['files']);r['files']['OPTIONS.json']='0'*64
    run_identity=folder/'wrong-identity.json';run_identity.write_text(json.dumps(r))
   output=folder/'result.jsonl'
   argv=['/usr/bin/sandbox-exec','-p','(version 1) (allow default) (deny network*)',binary,'--mode','correctness','--root',str(ROOT),'--fixtures',str(fixtures),'--identity',str(run_identity),'--output',str(output)]
   p=subprocess.run(argv,capture_output=True,text=True,timeout=90)
   log=args.output/(name+'.log');log.write_text(p.stdout+p.stderr)
   assert p.returncode==65 and not output.exists(),(name,p.returncode,p.stderr)
   error=json.loads(p.stderr)['error'];assert error['category']=='input'
   records.append({'case':name,'status':'passed','argv':argv,'exit_status':p.returncode,'output_created':False,'peer_decode_started':False,'network':'OS deny network*','log':log.name,'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'error':error})
 (args.output/'RESULT.json').write_text(json.dumps({'status':'passed','cases':records,'scope':'Actual binary rejects bad local input/provenance before decoding; no network/refetch allowed.'},indent=2)+'\n');print(json.dumps({'status':'passed','cases':len(records),'network':'denied'},indent=2))
if __name__=='__main__':main()
