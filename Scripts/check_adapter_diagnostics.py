#!/usr/bin/env python3
"""Scope supported compiler diagnostics to all adapter-owned Swift sources."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import qualify

ROOT=Path(__file__).absolute().parents[1]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--profile',type=Path,required=True)
    ap.add_argument('--dependencies',type=Path,required=True);ap.add_argument('--provenance',type=Path,required=True)
    ap.add_argument('--checkouts',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();profile=json.loads(args.profile.read_text());kind=qualify.validate_profile(profile)
    provenance=json.loads(args.provenance.read_text());assert provenance['instrumentation']=='none'
    for relative,digest in provenance['copied_files'].items():assert sha(args.dependencies/relative)==digest
    args.output.mkdir(parents=True,exist_ok=True)
    sources=sorted((ROOT/'Sources/JSONVapor').glob('*.swift'));assert len(sources)==5
    argv=[profile['compiler'],'-typecheck','-parse-as-library','-swift-version','6','-module-name','JSONVapor',
          '-package-name','swift_json_vapor','-warnings-as-errors','-strict-memory-safety',
          '-I',str(args.dependencies/'Modules'),'-module-cache-path',str(args.output/'modules')]
    if kind=='macos':
        arch={'aarch64':'arm64','x86_64':'x86_64'}[qualify.architecture(profile['architecture'])]
        argv+=['-sdk',profile['sdk'],'-target',arch+'-apple-macos27.0']
    maps=args.dependencies/'GeneratedModuleMaps'
    for path in sorted(maps.glob('*.modulemap')):
        if not (args.dependencies/'Modules'/(path.stem+'.swiftmodule')).exists():
            argv+=['-Xcc','-fmodule-map-file='+str(path.absolute())]
    for include in sorted(args.checkouts.glob('*/Sources/*/include')):argv+=['-Xcc','-I'+str(include.absolute())]
    argv += [str(path) for path in sources]
    env,_,_=qualify.selected_environment(profile,os.environ)
    result=subprocess.run(argv,capture_output=True,text=True,env=env)
    log=args.output/'adapter.log';log.write_text(result.stdout+result.stderr)
    report={'status':'passed' if result.returncode==0 else 'failed','argv':argv,'exit_status':result.returncode,
            'sources':{str(path.relative_to(ROOT)):sha(path) for path in sources},
            'compiler_sha256':sha(Path(profile['compiler'])),'dependency_provenance_sha256':sha(args.provenance),
            'output':str(log),'output_sha256':sha(log),'executed_tests':0,
            'scope':'All five adapter Swift sources typechecked with warnings-as-errors and strict memory safety; upstream and foreign-language implementations excluded from these flags, using identified ordinary native modules'}
    (args.output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
    print(log.read_text());print(json.dumps({k:report[k] for k in ['status','exit_status','scope']},indent=2))
    return result.returncode

if __name__=='__main__':sys.exit(main())
