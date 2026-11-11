#!/usr/bin/env python3
"""Require a successful nonempty sanitizer test execution, not just a build."""
import argparse
import hashlib
import json
from pathlib import Path
import re

def validate(receipt,log):
    if receipt['exit_status']!=0 or receipt['timed_out'] or receipt['capacity_exhausted']:
        raise ValueError('Instrumented test command did not pass')
    if hashlib.sha256(log).hexdigest()!=receipt['output_sha256']:raise ValueError('Test output hash mismatch')
    text=log.decode(errors='replace');matches=re.findall(r'Test run with (\d+) tests? in (\d+) suites? passed',text)
    if len(matches)!=1 or any(int(x)<1 for x in matches[0]):raise ValueError('Missing unique nonzero successful test summary')
    if 'Skipping XCTest discovery' in text or re.search(r'\b(?:Test|Suite)\b[^\n]*\bskipped\b',text,re.IGNORECASE):raise ValueError('Test discovery or execution was skipped')
    if re.search(r'(ERROR: (?:AddressSanitizer|LeakSanitizer)|SUMMARY: (?:AddressSanitizer|LeakSanitizer))',text):raise ValueError('Sanitizer reported an error')
    return {'tests':int(matches[0][0]),'suites':int(matches[0][1])}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--receipt',type=Path,required=True);ap.add_argument('--baseline',type=Path);args=ap.parse_args()
    r=json.loads(args.receipt.read_text());counts=validate(r,(args.receipt.parent/r['output']).read_bytes())
    if args.baseline:
        b=json.loads(args.baseline.read_text());baseline=validate(b,(args.baseline.parent/b['output']).read_bytes())
        if counts!=baseline:raise ValueError('Instrumented execution does not match the full test-run counts')
    print(json.dumps({'status':'passed','counts':counts},indent=2))
if __name__=='__main__':main()
