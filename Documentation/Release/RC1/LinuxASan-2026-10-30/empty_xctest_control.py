from pathlib import Path
import subprocess,hashlib,json,os
r=Path('/src/.qualification/Codespace-ASan');s=r/'empty-xctest-control.swift';s.write_text('import XCTest\nXCTMain([])\n');binary=r/'empty-xctest-control';cmd=['/usr/bin/swiftc','-sanitize=address',str(s),'-o',str(binary)];c=subprocess.run(cmd,capture_output=True,text=True,timeout=120);(r/'empty-xctest-compile.log').write_text(c.stdout+c.stderr)
result={'source_sha256':hashlib.sha256(s.read_bytes()).hexdigest(),'compile_argv':cmd,'compile_exit':c.returncode,'scope':'Independent empty XCTest control, not shipping suite; default leak detection'}
if c.returncode==0:
 env=dict(os.environ);env.pop('ASAN_OPTIONS',None);env.pop('LSAN_OPTIONS',None);x=subprocess.run([str(binary)],capture_output=True,text=True,env=env,timeout=60);(r/'empty-xctest-run.log').write_text(x.stdout+x.stderr);result.update(run_exit=x.returncode,binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),leak_report='ERROR: LeakSanitizer' in x.stderr,empty_suite='Executed 0 tests' in x.stdout)
(r/'empty-xctest-control.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
