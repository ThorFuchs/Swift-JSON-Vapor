#!/usr/bin/env python3
"""Verify Linux's actual ASan test runner, objects and unsuppressed runtime."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

def require(condition,message):
    if not condition: raise ValueError(message)

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def validate_log(text):
    matches=re.findall(r'Test run with (\d+) tests? in (\d+) suites? passed',text)
    require(len(matches)==1 and int(matches[0][0])>0 and int(matches[0][1])>0,'Missing unique nonzero successful Swift Testing summary')
    require('Skipping XCTest discovery' not in text and not re.search(r'\b(?:Test|Suite)\b[^\n]*\bskipped\b',text,re.IGNORECASE),'Test discovery or execution was skipped')
    require('AddressSanitizer Init done' in text and 'LeakSanitizer: checking for leaks' in text,'ASan/LeakSanitizer runtime proof missing')
    require(not re.search(r'(ERROR: (?:AddressSanitizer|LeakSanitizer)|SUMMARY: (?:AddressSanitizer|LeakSanitizer))',text),'Sanitizer reported an error')
    return {'tests':int(matches[0][0]),'suites':int(matches[0][1])}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    r=json.loads(args.receipt.read_text());ctx=r['lane_context']
    require(ctx['platform']=='linux' and ctx['instrumentation']=='address','Expected native Linux ASan receipt')
    require(r['exit_status']==0 and not r['timed_out'] and not r['capacity_exhausted'],'ASan command did not pass')
    require(r['environment'].get('ASAN_OPTIONS')=='verbosity=1:detect_leaks=1','Unexpected sanitizer options')
    require(not r['environment'].get('LSAN_OPTIONS'),'LeakSanitizer options are not accepted')
    log=args.receipt.parent/r['output'];require(sha(log)==r['output_sha256'],'ASan log hash mismatch');counts=validate_log(log.read_text(errors='replace'))
    products=Path(r['lane_paths']['scratch'])/'out/Products';runners=list(products.rglob('JSONVaporTests-test-runner'))
    require(len(runners)==1 and runners[0].is_file(),'Expected one actual Linux test runner')
    runner=runners[0];directory=runner.parent;probes=[]
    def run(argv):
        p=subprocess.run(argv,capture_output=True,text=True,timeout=60);probes.append({'argv':argv,'exit_status':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
        require(p.returncode==0,'Artifact inspection failed: '+argv[0]);return p.stdout
    symbols=run(['nm','-D',str(runner)]);require(re.search(r'\b[Tt]\s+__asan_init\b',symbols),'Static ASan initialization symbol missing')
    run(['readelf','-h',str(runner)]);run(['ldd',str(runner)])
    objects=[]
    for name in ['JSONVapor','JSON','JSONSchema','Vapor']:
        p=directory/(name+'.o');require(p.is_file(),'Missing merged object: '+name)
        markers=sorted(set(re.findall(r'__asan_[A-Za-z0-9_]+',run(['nm','-u',str(p)]))))
        require(markers,'ASan symbols absent from '+name);objects.append({'name':name,'path':str(p),'sha256':sha(p),'asan_symbols':markers})
    require(not args.output.exists(),'Output already exists')
    report={'status':'passed','scope':'Linux native ASan test execution and actual ELF/object/runtime proof','runner':str(runner),'runner_sha256':sha(runner),'receipt_sha256':sha(args.receipt),'counts':counts,'objects':objects,'probes':probes}
    args.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','counts':counts},indent=2))
if __name__=='__main__':main()
