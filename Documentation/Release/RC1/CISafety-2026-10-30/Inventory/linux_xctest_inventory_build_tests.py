from pathlib import Path
import hashlib,json,os,subprocess
root=Path('/work');rows=[]
for name in ['swift-testing','xctest']:
 p=root/name;scratch=p/'.build-via-build-tests';env=dict(os.environ)
 for k in ['ASAN_OPTIONS','LSAN_OPTIONS','TSAN_OPTIONS','LD_PRELOAD']:env.pop(k,None)
 commands=[['swift','build','--package-path',str(p),'--scratch-path',str(scratch),'--build-tests','-c','debug','--sanitize','address','--enable-index-store','-j','2'],
           ['swift','test','list','--package-path',str(p),'--scratch-path',str(scratch),'--sanitize','address','--enable-xctest','--disable-swift-testing','--skip-build']]
 for index,cmd in enumerate(commands):
  r=subprocess.run(cmd,capture_output=True,text=True,timeout=300,env=env);log=root/(name+('-build-tests.log' if index==0 else '-build-tests-list.log'));log.write_text(r.stdout+r.stderr)
  rows.append({'name':name,'phase':'build' if index==0 else 'list','argv':cmd,'exit_status':r.returncode,'output_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'stdout':r.stdout,'stderr_tail':r.stderr[-1000:]})
  if r.returncode:break
(root/'BUILD_TESTS_RESULT.json').write_text(json.dumps({'scope':'Native Linux ASan build-tests and XCTest discovery controls; not adapter or CI execution','cases':rows},indent=2)+'\n');print(json.dumps(rows,indent=2))
