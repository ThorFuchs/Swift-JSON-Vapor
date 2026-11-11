#!/usr/bin/env python3
"""Disabled CI safety lanes. Plan output is not native execution evidence."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT=Path(__file__).absolute().parents[1]
LOCK='034b92905444af435174213bad3d62813bd5fd656e687c7402779465938c865c'

def require(condition,message):
    if not condition:raise ValueError(message)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--profile',type=Path,required=True);ap.add_argument('--evidence-dir',type=Path,required=True)
    ap.add_argument('--lane',choices=['diagnostics','asan','asan-demo'],required=True);ap.add_argument('--plan-only',action='store_true');args=ap.parse_args()
    out=args.evidence_dir.absolute();out.mkdir(parents=True,exist_ok=True);profile=args.profile.absolute();kind=json.loads(profile.read_text())['platform'];plan=[]
    require(kind in {'macos','linux'},'Unknown platform');require(args.lane!='asan-demo' or kind=='macos','Instrumented demo is prepared on macOS only')
    require(not sys.flags.optimize,'Qualification assertions must remain enabled')
    for key in ['ASAN_OPTIONS','LSAN_OPTIONS','TSAN_OPTIONS','UBSAN_OPTIONS','LD_PRELOAD','DYLD_INSERT_LIBRARIES']:
        require(not os.environ.get(key),'Inherited runtime override is not allowed: '+key)
    if not args.plan_only:require(sha(ROOT/'Package.resolved')==LOCK,'Root lock does not match the approved baseline')
    host=out/'ci-safety-host.json';host.write_text(json.dumps({'system':platform.system(),'machine':platform.machine(),
        'github':{k:os.environ.get(k) for k in ['GITHUB_SHA','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT','GITHUB_REPOSITORY','RUNNER_ARCH','RUNNER_ENVIRONMENT']},
        'image_index':os.environ.get('QUALIFICATION_IMAGE_INDEX'),'image_child':os.environ.get('QUALIFICATION_IMAGE_CHILD'),
        'scope':'Context only; provider-native architecture and actual image provenance require independent verification','plan_only':args.plan_only},indent=2)+'\n')
    def run(argv):
        argv=list(map(str,argv));plan.append(argv)
        if not args.plan_only:subprocess.run(argv,cwd=ROOT,check=True)
    def q(label,lane,package,command,instrument='none',environment=None):
        argv=[sys.executable,'-B',ROOT/'Scripts/qualify.py','--wave','CI-Safety','--profile',profile,'--evidence-dir',out,
              '--host-evidence',host,'--label',label,'--lane',lane,'--package',package,'--configuration','debug',
              '--instrumentation',instrument,'--timeout','1800','--min-free-bytes','4500000000','--disk-floor-bytes','2500000000']
        if environment:argv+=['--environment',environment]
        run(argv+['--',*command])
        if not args.plan_only:
            receipt=json.loads((out/(label+'.json')).read_text())
            require(receipt['source_before']['identity_sha256']==receipt['source_after']['identity_sha256'],'Source changed during safety lane: '+label)
            require(sha(ROOT/'Package.resolved')==LOCK,'Root lock changed during safety lane')
    common=['-j','2','-Xswiftc','-j2','-Xswiftc','-gnone','-Xcc','-g0','--disable-index-store','--force-resolved-versions']
    if args.lane=='diagnostics':
        lane='diagnostics';scratch=out/'lanes'/lane/'scratch';dep=out/'DIAGNOSTIC_DEPENDENCIES';provenance=out/'diagnostic-provenance.json'
        q('ci-diagnostics-build',lane,ROOT,['swift','build','-c','debug',*common])
        q('ci-diagnostics-graph',lane,ROOT,[sys.executable,'-B',ROOT/'Scripts/verify_graph.py','--scratch-path',scratch,'--package',ROOT,'--output',out/'diagnostic-graph.json'])
        run([sys.executable,'-B',ROOT/'Scripts/ci_diagnostic_modules.py','--receipt',out/'ci-diagnostics-build.json','--destination',dep,'--provenance',provenance])
        q('ci-diagnostics-check',lane,ROOT,[sys.executable,'-B',ROOT/'Scripts/check_adapter_diagnostics.py','--profile',profile,'--dependencies',dep,'--provenance',provenance,'--checkouts',scratch/'checkouts','--output',out/'ADAPTER-DIAGNOSTICS'])
    elif args.lane=='asan':
        lane='root-asan';scratch=out/'lanes'/lane/'scratch'
        env='ASAN_OPTIONS=verbosity=1:detect_leaks=1' if kind=='linux' else None
        # XCTest discovery needs indexing with this SwiftPM; disabling it can
        # silently omit real XCTest cases even when XCTest is enabled.
        test_options=[option for option in common if option!='--disable-index-store']
        q('ci-asan-tests',lane,ROOT,['swift','test','-c','debug','--sanitize','address',*test_options],instrument='address',environment=env)
        q('ci-asan-graph',lane,ROOT,[sys.executable,'-B',ROOT/'Scripts/verify_graph.py','--scratch-path',scratch,'--package',ROOT,'--output',out/'asan-graph.json'],instrument='address')
        if kind=='linux':
            run([sys.executable,'-B',ROOT/'Scripts/ci_asan_inspect.py','--receipt',out/'ci-asan-tests.json','--output',out/'asan-artifact.json'])
        else:
            if args.plan_only:bundle=Path('<discovered XCTest bundle>');binary=Path('<discovered XCTest executable>');runtime=Path('<discovered bundle ASan runtime>');xctest=Path('<profile developer_dir>/usr/bin/xctest')
            else:
                bundles=list((scratch/'out/Products').rglob('JSONVaporTests.xctest'));require(len(bundles)==1,'Expected one XCTest bundle');bundle=bundles[0]
                binary=bundle/'Contents/MacOS/JSONVaporTests';runtime=bundle/'Contents/Frameworks/libclang_rt.asan_osx_dynamic.dylib';xctest=Path(json.loads(profile.read_text())['developer_dir'])/'usr/bin/xctest'
                require(binary.is_file() and runtime.is_file() and xctest.is_file(),'Missing XCTest executable or ASan runtime')
            q('ci-asan-runtime',lane,ROOT,['env','DYLD_PRINT_LIBRARIES=1','DYLD_INSERT_LIBRARIES='+str(runtime),xctest,bundle],instrument='address')
            run([sys.executable,'-B',ROOT/'Scripts/ci_asan_verify_summary.py','--receipt',out/'ci-asan-runtime.json','--baseline',out/'ci-asan-tests.json'])
            run([sys.executable,'-B',ROOT/'Scripts/inspect_native_artifact.py','--binary',binary,'--receipt',out/'ci-asan-runtime.json','--output',out/'asan-artifact.json'])
    else:
        lane='demo-asan';example=ROOT/'Examples/VaporServer';scratch=out/'lanes'/lane/'scratch'
        q('ci-asan-demo-build',lane,example,['swift','build','-c','debug','--sanitize','address',*common],instrument='address')
        q('ci-asan-demo-graph',lane,example,[sys.executable,'-B',ROOT/'Scripts/verify_graph.py','--scratch-path',scratch,'--package',example,'--output',out/'asan-demo-graph.json'],instrument='address')
        q('ci-asan-demo-bin',lane,example,['swift','build','-c','debug','--sanitize','address','--show-bin-path','--force-resolved-versions'],instrument='address')
        discovery=out/'asan-demo-binary.json'
        run([sys.executable,'-B',ROOT/'Scripts/discover_executable.py','--query-receipt',out/'ci-asan-demo-bin.json','--build-receipt',out/'ci-asan-demo-build.json','--product','VaporJSONExample','--output',discovery])
        binary='<discovered ASan demo>' if args.plan_only else json.loads(discovery.read_text())['binary']
        harness=out/'CI_HARNESS';harness.mkdir(exist_ok=True)
        source=(ROOT/'Scripts/http_witness.py').read_text();needle='env=demo_environment(os.environ, port)';require(source.count(needle)==1,'Unexpected HTTP witness source')
        traced=source.replace(needle,needle+"; env['DYLD_PRINT_LIBRARIES']='1'")
        marker="        encoded=json.dumps(report,indent=2)+'\\n'";require(traced.count(marker)==1,'Unexpected HTTP receipt generation')
        traced=traced.replace(marker,"        for line in logs.decode(errors='replace').splitlines():\n            if 'libclang_rt.asan' in line: print(line)\n"+marker)
        (harness/'http_witness.py').write_text(traced);shutil.copy2(ROOT/'Scripts/http_json_oracle.py',harness/'http_json_oracle.py')
        (out/'http-witness-loader.py.txt').write_text(traced)
        q('ci-asan-demo-http',lane,example,[sys.executable,'-B',harness/'http_witness.py','--binary',binary,'--output',out/'HTTP','--source-root',ROOT,'--discovery-receipt',discovery],instrument='address')
        run([sys.executable,'-B',ROOT/'Scripts/ci_asan_http_verify.py','--receipt',out/'ci-asan-demo-http.json','--http',out/'HTTP/HTTP_RECEIPTS.json',
             '--discovery',discovery,'--harness',harness/'http_witness.py','--oracle',harness/'http_json_oracle.py'])
        run([sys.executable,'-B',ROOT/'Scripts/inspect_native_artifact.py','--binary',binary,'--receipt',out/'ci-asan-demo-http.json','--output',out/'asan-demo-artifact.json'])
    report={'status':'plan-only' if args.plan_only else 'passed','platform':kind,'lane':args.lane,'native_execution':not args.plan_only,'commands':plan,'tsan':'not attempted: existing external compiler blocker'}
    (out/'CI_SAFETY_RECIPE.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'lane':args.lane,'commands':len(plan)},indent=2))
if __name__=='__main__':main()
