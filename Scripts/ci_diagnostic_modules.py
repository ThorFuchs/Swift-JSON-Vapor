#!/usr/bin/env python3
"""Bind adapter-only diagnostics to ordinary modules from one recorded build."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(condition,message):
    if not condition: raise ValueError(message)

def materialize(receipt_path, destination, provenance):
    receipt_path=Path(receipt_path);r=json.loads(receipt_path.read_text());context=r['lane_context']
    require(r['exit_status']==0 and not r['timed_out'] and context['instrumentation']=='none' and context['configuration']=='debug', 'Need a successful ordinary Debug build')
    require(sha(receipt_path.parent/r['output'])==r['output_sha256'],'Build log hash mismatch')
    scratch=Path(r['lane_paths']['scratch']);output=scratch/'out';inter=output/'Intermediates.noindex'
    destination=Path(destination);require(not destination.exists() and not Path(provenance).exists(),'Use fresh output paths')
    modules=destination/'Modules';modules.mkdir(parents=True)
    if context['platform']=='macos':
        origins=[output/'Products/Debug'];maps=inter/'GeneratedModuleMaps'
    elif context['platform']=='linux':
        origins=[p for p in inter.rglob('Modules') if p.is_dir() and 'Objects-normal' in p.parts]
        maps=inter/'GeneratedModuleMaps-linux-x86_64'
    else:raise ValueError('Unsupported diagnostics platform')
    require(origins and maps.is_dir(),'Expected native build modules or maps not found')
    for origin in origins:
        for p in origin.iterdir():
            if p.is_symlink() or p.name.startswith('JSONVapor.'):continue
            if p.is_dir() and p.name.endswith('.swiftmodule'):
                target=modules/p.name
                require(not target.exists(),'Duplicate module directory: '+p.name)
                shutil.copytree(p,target,symlinks=False)
                continue
            if not p.is_file():continue
            if context['platform']=='macos' and not p.name.endswith(('.swiftmodule','.swiftdoc','.swiftsourceinfo')):continue
            target=modules/p.name
            if target.exists():require(sha(target)==sha(p),'Conflicting module identity: '+p.name)
            else:shutil.copy2(p,target)
    for name in ['JSON.swiftmodule','JSONSchema.swiftmodule','Vapor.swiftmodule']:
        require((modules/name).exists(),'Missing required module: '+name)
    shutil.copytree(maps,destination/'GeneratedModuleMaps')
    files={p.relative_to(destination).as_posix():sha(p) for p in sorted(destination.rglob('*')) if p.is_file() and not p.is_symlink()}
    result={'instrumentation':'none','source_build_receipt':str(receipt_path),'source_build_receipt_sha256':sha(receipt_path),
            'copied_files':files,'scope':'Actual ordinary Debug dependency modules and maps; adapter module excluded'}
    Path(provenance).write_text(json.dumps(result,indent=2)+'\n')
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--destination',type=Path,required=True);ap.add_argument('--provenance',type=Path,required=True);args=ap.parse_args()
    result=materialize(args.receipt,args.destination,args.provenance);print(json.dumps({'status':'passed','copied_files':len(result['copied_files'])},indent=2))
if __name__=='__main__':main()
