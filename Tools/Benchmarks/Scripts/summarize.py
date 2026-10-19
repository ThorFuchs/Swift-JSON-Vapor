#!/usr/bin/env python3
"""Publish only a raw-hash-bound, fully qualified and completely validated summary."""
import argparse,json,sys
from pathlib import Path
from evidence import EvidenceError,immutable_json,make_summary

def main():
 ap=argparse.ArgumentParser();ap.add_argument('raw',type=Path);ap.add_argument('--qualification',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--test-only',action='store_true');args=ap.parse_args()
 try:
  result=make_summary(args.qualification,args.raw,args.test_only);immutable_json(args.output,result);print(json.dumps({'status':result['status'],'raw_sha256':result['raw_sha256'],'qualification_sha256':result['qualification_sha256']},indent=2))
 except (EvidenceError,OSError,KeyError,TypeError,ValueError) as e:
  print(json.dumps({'status':'rejected','category':'evidence-validation','error_type':type(e).__name__,'reason':str(e),'summary_published':False}),file=sys.stderr);return 65
 return 0
if __name__=='__main__':sys.exit(main())
