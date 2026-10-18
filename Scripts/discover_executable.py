#!/usr/bin/env python3
"""Bind an executable to a successful build and actual SwiftPM --show-bin-path query."""
import argparse
import hashlib
import json
import os
from pathlib import Path

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--query-receipt',type=Path,required=True)
    ap.add_argument('--build-receipt',type=Path,required=True)
    ap.add_argument('--product',required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    assert '/' not in args.product and args.product not in {'','.','..'}
    query=json.loads(args.query_receipt.read_text()); build=json.loads(args.build_receipt.read_text())
    assert query['exit_status']==build['exit_status']==0 and not query['timed_out'] and not build['timed_out']
    assert '--show-bin-path' in query['argv'] and query['argv'][1]=='build'
    assert build['argv'][1] in {'build','test','run'} and '--show-bin-path' not in build['argv']
    assert query['lane_paths']==build['lane_paths'] and query['lane_context']==build['lane_context']
    assert query['toolchain']==build['toolchain']
    for receipt,path in [(query,args.query_receipt),(build,args.build_receipt)]:
        assert sha(path.parent/receipt['output'])==receipt['output_sha256']
    lines=(args.query_receipt.parent/query['output']).read_text().splitlines()
    paths={Path(line.strip()) for line in lines if line.startswith('/') and Path(line.strip()).is_dir()}
    assert len(paths)==1,paths
    binary=paths.pop()/args.product
    assert binary.is_absolute() and binary.is_file() and os.access(binary,os.X_OK),binary
    query_sources=json.loads((args.query_receipt.parent/query['source_before']['map']).read_text())
    root=Path(query['source_root']); package=Path(query['package_path'])
    prefix=(package.relative_to(root).as_posix()+'/' if package!=root else '') if package.is_relative_to(root) else '@package/'
    def compiled(mapping):
        return {key:value for key,value in mapping.items()
                if key in {'Package.swift','Package.resolved',prefix+'Package.swift',prefix+'Package.resolved'}
                or key.startswith('Sources/') or key.startswith(prefix+'Sources/')}
    for phase in ['source_before','source_after']:
        build_sources=json.loads((args.build_receipt.parent/build[phase]['map']).read_text())
        assert compiled(query_sources)==compiled(build_sources),'Compiled inputs changed before discovery'
    report={'status':'passed','binary':str(binary),'binary_sha256':sha(binary),'binary_bytes':binary.stat().st_size,
            'query_receipt':str(args.query_receipt.absolute()),'query_receipt_sha256':sha(args.query_receipt),
            'build_receipt':str(args.build_receipt.absolute()),'build_receipt_sha256':sha(args.build_receipt),
            'lane_context':query['lane_context'],'toolchain':query['toolchain'],
            'source_identity':build['source_before'],'locks':build['locks_after']}
    assert not args.output.exists(),'Use a fresh discovery output'
    args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__=='__main__': main()
