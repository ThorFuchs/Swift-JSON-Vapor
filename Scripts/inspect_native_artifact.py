#!/usr/bin/env python3
"""Inspect actual binary/object instrumentation and runtime identities before cleanup."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--binary',type=Path,required=True)
    ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args();receipt=json.loads(args.receipt.read_text());binary=args.binary.absolute()
    assert receipt['exit_status']==0 and binary.is_file()
    probes=[]
    def run(argv):
        p=subprocess.run(argv,capture_output=True,text=True,timeout=40)
        probes.append({'argv':argv,'exit_status':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
        assert p.returncode==0,(argv,p.stderr)
        return p.stdout
    run(['file',str(binary)])
    libraries=run(['otool','-L',str(binary)] if platform.system()=='Darwin' else ['ldd',str(binary)])
    symbols=run(['nm','-u',str(binary)])
    instrument=receipt['lane_context']['instrumentation']
    marker={'address':'asan','thread':'tsan'}.get(instrument)
    if marker: assert '__'+marker+'_' in symbols,'Executable lacks expected sanitizer imports'
    objects=[]
    for path in sorted(binary.parent.glob('*.o')):
        p=subprocess.run(['nm','-u',str(path)],capture_output=True,text=True,timeout=30)
        assert p.returncode==0
        objects.append({'target':path.stem,'object_sha256':sha(path),
                        'sanitizer_symbols':sorted(set(re.findall(r'\b_+(?:asan|tsan)_[A-Za-z0-9_]+',p.stdout)))})
    # XCTest bundles keep the shipping merged objects beside the bundle, not inside it.
    if not objects:
        for parent in binary.parents:
            if parent.suffix=='.xctest':
                for path in sorted(parent.parent.glob('*.o')):
                    p=subprocess.run(['nm','-u',str(path)],capture_output=True,text=True,timeout=30)
                    assert p.returncode==0
                    objects.append({'target':path.stem,'object_sha256':sha(path),
                        'sanitizer_symbols':sorted(set(re.findall(r'\b_+(?:asan|tsan)_[A-Za-z0-9_]+',p.stdout)))})
                break
    if marker:
        for target in ['JSONVapor','JSON','JSONSchema','Vapor']:
            rows=[r for r in objects if r['target']==target]
            assert len(rows)==1 and any(marker in symbol for symbol in rows[0]['sanitizer_symbols']),target
    log=(args.receipt.parent/receipt['output']).read_text(errors='replace')
    runtimes=[]
    for line in log.splitlines():
        if 'libclang_rt.' not in line or (marker and marker not in line):continue
        match=re.search(r'(/.*?libclang_rt\.[^\s]+\.(?:dylib|so))',line)
        if not match:continue
        path=Path(match.group(1))
        if path.is_file() and not any(r['path']==str(path) for r in runtimes):
            runtimes.append({'path':str(path),'sha256':sha(path),'bytes':path.stat().st_size,'load_log_line':line})
    if marker:
        assert runtimes,'Instrumented execution needs an actual loader/runtime identity witness'
    report={'status':'passed','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'binary':str(binary),'binary_sha256':sha(binary),'binary_bytes':binary.stat().st_size,
            'build_receipt':str(args.receipt),'build_receipt_sha256':sha(args.receipt),
            'instrumentation':instrument,'probes':probes,'objects':objects,'runtime_load_evidence':runtimes,
            'runtime_load_scope':'DYLD/loader output when present; dependencies alone are not a runtime-load witness'}
    assert not args.output.exists();args.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'status':'passed','binary':str(binary),'binary_sha256':report['binary_sha256'],
                      'instrumentation':instrument,'merged_objects':len(objects),'runtime_load_records':len(runtimes)},indent=2))

if __name__=='__main__':main()
