from pathlib import Path
import hashlib,json,os,subprocess
root=Path('/work');rows=[]
for name in ['swift-testing','xctest']:
 p=root/name;cmd=['swift','test','list','--package-path',str(p),'--scratch-path',str(p/'.build-index-on'),'--sanitize','address','--enable-xctest','--disable-swift-testing','--skip-build']
 env=dict(os.environ)
 for k in ['ASAN_OPTIONS','LSAN_OPTIONS','TSAN_OPTIONS','LD_PRELOAD']:env.pop(k,None)
 r=subprocess.run(cmd,capture_output=True,text=True,timeout=120,env=env);log=root/(name+'-skip-build.log');log.write_text(r.stdout+r.stderr)
 rows.append({'name':name,'argv':cmd,'exit_status':r.returncode,'output_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'stdout':r.stdout,'stderr':r.stderr})
(root/'SKIP_BUILD_RESULT.json').write_text(json.dumps({'scope':'Native Linux XCTest enumeration against already-built ASan fixtures; not adapter or CI execution','cases':rows},indent=2)+'\n');print(json.dumps(rows,indent=2))
