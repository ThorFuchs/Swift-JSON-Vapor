#!/usr/bin/env python3
"""Isolate the original failing BasicContainers emit-module invocation, then remove only TSan as control."""
import argparse,hashlib,json,os,shlex,subprocess
from pathlib import Path

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--full-log',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    lines=args.full_log.read_text().splitlines()
    candidates=[shlex.split(line) for line in lines if line.startswith('/') and '/swift-frontend -frontend -emit-module ' in line and '-module-name BasicContainers ' in line]
    assert candidates and all(command==candidates[0] for command in candidates)
    original=candidates[0];assert '-sanitize=thread' in original
    args.output.mkdir(parents=True,exist_ok=True);rows=[]
    output_flags={'-o','-emit-module-doc-path','-emit-module-source-info-path','-emit-objc-header-path','-serialize-diagnostics-path','-emit-dependencies-path','-emit-abi-descriptor-path'}
    for name in ['ordinary','thread']:
        folder=args.output/name;folder.mkdir();argv=[];i=0
        while i<len(original):
            token=original[i]
            if token in output_flags:
                argv += [token,str((folder/Path(original[i+1]).name).absolute())];i+=2
            elif token in {'-module-cache-path','-clang-scanner-module-cache-path','-sdk-module-cache-path'}:
                argv += [token,str((folder/token[1:]).absolute())];i+=2
            elif token=='-sanitize=thread' and name=='ordinary':i+=1
            else:argv.append(token);i+=1
        p=subprocess.run(argv,capture_output=True,text=True,timeout=90)
        log=folder/'compiler.log';log.write_text(p.stdout+p.stderr)
        rows.append({'name':name,'argv':argv,'exit_status':p.returncode,'log':str(log),'log_sha256':sha(log),
                     'matching_original_diagnostic':"lifetime-dependent variable 'self' escapes its scope" in log.read_text()})
    sources={str(Path(arg)):sha(Path(arg)) for arg in original if arg.endswith('.swift') and Path(arg).is_file()}
    report={'status':'isolated' if rows[0]['exit_status']==0 and rows[1]['matching_original_diagnostic'] else 'inconclusive',
            'original_log_sha256':sha(args.full_log),'original_argv':original,'compiler_sha256':sha(Path(original[0])),
            'sources':sources,'commands':rows,'scope':'Compile-time module emission only; same pinned dependency source and identified already-built imports. Separate output/cache dirs; ordinary full SwiftPM control is g2-collections-control. No adapter tests or sanitized runtime executed.'}
    (args.output/'RESULT.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['status','scope']},indent=2))
    print(json.dumps([{k:r[k] for k in ['name','exit_status','matching_original_diagnostic']} for r in rows],indent=2))
    return 0 if report['status']=='isolated' else 1
if __name__=='__main__':raise SystemExit(main())
