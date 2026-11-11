from pathlib import Path
import hashlib,json,os,subprocess
root=Path('/work');results=[]
manifest='// swift-tools-version: 6.4\nimport PackageDescription\nlet package = Package(name: "InventoryProbe", targets: [.testTarget(name: "InventoryProbeTests")], swiftLanguageModes: [.v6])\n'
cases={'swift-testing':'import Testing\n@Test func swiftTestingControl() { #expect(true) }\n',
       'xctest':'import XCTest\nfinal class XCTestControl: XCTestCase { func testControl() { XCTAssertTrue(true) } }\n'}
for name,source in cases.items():
 p=root/name;(p/'Tests/InventoryProbeTests').mkdir(parents=True);(p/'Package.swift').write_text(manifest);(p/'Tests/InventoryProbeTests/Control.swift').write_text(source)
 cmd=['swift','test','list','--package-path',str(p),'--scratch-path',str(p/'.build'),'--sanitize','address','--enable-xctest','--disable-swift-testing','-j','2','--disable-index-store']
 env=dict(os.environ)
 for k in ['ASAN_OPTIONS','LSAN_OPTIONS','TSAN_OPTIONS','LD_PRELOAD']:env.pop(k,None)
 r=subprocess.run(cmd,capture_output=True,text=True,timeout=300,env=env);log=root/(name+'.log');log.write_text(r.stdout+r.stderr)
 results.append({'name':name,'argv':cmd,'exit_status':r.returncode,'output_sha256':hashlib.sha256(log.read_bytes()).hexdigest(),'source_sha256':hashlib.sha256(source.encode()).hexdigest(),'stdout':r.stdout,'stderr_tail':r.stderr[-1200:]})
(root/'RESULT.json').write_text(json.dumps({'scope':'Native Linux XCTest enumeration controls only, not adapter or CI execution','cases':results},indent=2)+'\n');print(json.dumps(results,indent=2))
