#!/usr/bin/env python3
"""Validate the actual instrumented demo's HTTP and loader evidence."""
import argparse
import hashlib
import json
from pathlib import Path

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def require(condition,message):
    if not condition:raise ValueError(message)
def verify(receipt_path,http_path,discovery_path,harness_path,oracle_path):
    receipt=json.loads(Path(receipt_path).read_text());http=json.loads(Path(http_path).read_text())
    require(receipt['exit_status']==0 and not receipt['timed_out'] and not receipt['capacity_exhausted'],'HTTP command failed')
    require(receipt['lane_context']['instrumentation']=='address','HTTP lane is not address-instrumented')
    require(sha(Path(receipt_path).parent/receipt['output'])==receipt['output_sha256'],'HTTP command log mismatch')
    require(http['status']=='passed' and http['instrumentation']=='address' and http['outside_repository'],'HTTP receipt did not pass')
    require(http['concurrent_successes']>=16 and http['independent_failure'] and http['server_logs_confidential'] and http['transport_failure_category_verified'],'HTTP isolation or classification witness missing')
    require(http['cancellation_categories_verified']==2 and len(http['receipts'])>=17,'HTTP cancellation or receipt evidence missing')
    discovery=json.loads(Path(discovery_path).read_text())
    require(http['discovery_sha256']==sha(discovery_path) and discovery['status']=='passed' and http['binary_sha256']==discovery['binary_sha256'],'Demo build identity mismatch')
    require(http['oracle_sources']['http_witness.py']==sha(harness_path) and http['oracle_sources']['http_json_oracle.py']==sha(oracle_path),'HTTP oracle identity mismatch')
    log=Path(http_path).parent/http['server_log'];require(sha(log)==http['server_log_sha256'],'Server log hash mismatch')
    require('libclang_rt.asan_osx_dynamic.dylib' in log.read_text(errors='replace'),'Actual server runtime load not observed')
    return {'receipts':len(http['receipts']),'binary_sha256':http['binary_sha256'],'server_log_sha256':http['server_log_sha256']}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--http',type=Path,required=True);ap.add_argument('--discovery',type=Path,required=True);ap.add_argument('--harness',type=Path,required=True);ap.add_argument('--oracle',type=Path,required=True);args=ap.parse_args()
    print(json.dumps({'status':'passed',**verify(args.receipt,args.http,args.discovery,args.harness,args.oracle)},indent=2))
if __name__=='__main__':main()
