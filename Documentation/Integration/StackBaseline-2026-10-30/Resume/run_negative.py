from pathlib import Path
import json, subprocess, re, sys, hashlib, shutil
base=Path('/private/tmp/sjv-stack-public-core-20261030/Examples/PublicCoreConsumer')
lane=Path('/Users/thorfuchs/Projects/Swift-JSON-Vapor/.qualification/StackBaseline-2026-10-30/lanes/public-core')
out=Path('/Users/thorfuchs/Projects/Swift-JSON-Vapor/.qualification/StackBaseline-2026-10-30/public-negative-results');out.mkdir()
probe=base/'Sources/PublicCoreConsumer/Probe.swift'
expect=json.loads((base/'negative-expectations.json').read_text()); sources=sorted((base/'Negative').glob('*.swift'))
cmd=['/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift','build','--package-path',str(base),'--scratch-path',str(lane/'scratch'),'--cache-path',str(lane/'cache'),'--config-path',str(lane/'configuration'),'--security-path',str(lane/'security'),'--manifest-cache','local','-c','debug','-j','2','-Xswiftc','-j2','-Xswiftc','-gnone','-Xcc','-g0','--disable-index-store','--force-resolved-versions']
rows=[]; result={'command':cmd,'expected_count':len(expect),'source_count':len(sources),'probes':rows,'control':None}
def save(): (out/'results.json').write_text(json.dumps(result,indent=2)+'\n')
try:
 if set(expect)!=set(s.stem for s in sources): raise ValueError('probe list differs from expectations')
 for source in sources:
  if shutil.disk_usage(base).free < 2100000000: raise RuntimeError('disk reserve approaching floor')
  probe.write_bytes(source.read_bytes());spec=expect[source.stem]
  try:
   p=subprocess.run(cmd,capture_output=True,text=True,timeout=90); diagnostic=p.stdout+p.stderr
  except subprocess.TimeoutExpired:
   rows.append({'probe':source.stem,'timeout':True,'passed':False});save();raise
  (out/(source.stem+'.log')).write_text(diagnostic)
  errors=[line for line in diagnostic.splitlines() if re.search(r'Probe.swift:\d+:\d+: error:',line)]
  intended=[line for line in errors if spec['reason'] in line and spec['member'] in line and (spec['reason'] in ('cannot assign','inaccessible') or spec['type'] in line)]
  valid=p.returncode!=0 and bool(intended) and len(intended)==len(errors)
  rows.append({'probe':source.stem,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'exit':p.returncode,'expected':spec,'diagnostics':errors,'passed':valid});save();print(source.stem,'passed' if valid else 'FAILED',flush=True)
  probe.unlink()
  if not valid: break
finally:
 probe.unlink(missing_ok=True)
 try:
  p=subprocess.run(cmd,capture_output=True,text=True,timeout=90);(out/'positive-control.log').write_text(p.stdout+p.stderr);result['control']={'exit':p.returncode,'passed':p.returncode==0}
 except subprocess.TimeoutExpired: result['control']={'timeout':True,'passed':False}
 save()
sys.exit(0 if len(rows)==len(expect) and all(x['passed'] for x in rows) and result['control']['passed'] else 1)
