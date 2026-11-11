from pathlib import Path
import hashlib,json,os,subprocess
root=Path('/work');rows=[]
for name in ['swift-testing','xctest']:
 p=root/name;cmd=['swift','test','list','--package-path',str(p),'--scratch-path',str(p/'.build-index-on'),'--sanitize','address','--enable-xctest','--disable-swift-testing','-j','2']
 env=dict(os.environ)
 for k in ['ASAN_OPTIONS','LSAN_OPTIONS','TSAN_OPTIONS','LD_PRELOAD']:env.pop(k,None)
 r=subprocess.run(cmd,capture_output=True,text=True,timeout=300,env=env);log=root/(name+'-index-on.log');log.write_text(r.stdout+r.stderr)
 rows.append({'name':name,'argv':cmd,'exit_status':r.returncode,'output_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'stdout':r.stdout,'stderr_tail':r.stderr[-1600:]})
(root/'INDEX_ON_RESULT.json').write_text(json.dumps({'scope':'Native Linux XCTest enumeration controls with indexing enabled; not adapter or CI execution','cases':rows},indent=2)+'\n');print(json.dumps(rows,indent=2))
