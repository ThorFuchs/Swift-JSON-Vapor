#!/usr/bin/env python3
"""Freeze actual compiled benchmark inputs and an actual discovered Release binary."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).absolute().parents[3];PACKAGE=ROOT/'Tools/Benchmarks'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--build-receipt',type=Path,required=True);ap.add_argument('--discovery',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 build=json.loads(args.build_receipt.read_text());discovery=json.loads(args.discovery.read_text());assert build['exit_status']==0 and discovery['status']=='passed'
 assert build['lane_context']['configuration']=='release' and build['lane_context']['instrumentation']=='none'
 assert discovery['build_receipt_sha256']==sha(args.build_receipt) and sha(Path(discovery['binary']))==discovery['binary_sha256']
 assert not args.output.exists()
 names=[p.relative_to(PACKAGE).as_posix() for p in sorted((PACKAGE/'Sources').rglob('*.swift'))]+[p.relative_to(PACKAGE).as_posix() for p in sorted((PACKAGE/'Scripts').glob('*.py'))]+['Package.swift','Package.resolved','OPTIONS.json','MODEL_COVERAGE.json','MODEL.md','Fixtures/IDENTITIES.json']
 files={name:sha(PACKAGE/name) for name in names}
 for phase in ['source_before','source_after']:
  source=json.loads((args.build_receipt.parent/build[phase]['map']).read_text())
  for name,digest in files.items():assert source['Tools/Benchmarks/'+name]==digest,(phase,name)
 peers={'Swift-JSON':'1.5.1@0dc4e1991e8320edcbc666d4f5bac1b13e181b01','YYJSON':'0.6.0@ecccc733f4817f483f79db348f34237c39a6bcce','Foundation':'selected SDK/compiler; '+build['toolchain']}
 lock=json.loads((PACKAGE/'Package.resolved').read_text())['pins'];assert len(lock)==2
 for pin in lock:
  key={'swift-json':'Swift-JSON','swift-yyjson':'YYJSON'}[pin['identity']];assert pin['state']['version']+'@'+pin['state']['revision']==peers[key]
 report={'binary':discovery['binary'],'binary_sha256':discovery['binary_sha256'],'files':files,'peers':peers,'model_sha256':files['Sources/BenchmarkCore/Models.swift'],'options_sha256':files['OPTIONS.json'],'toolchain':build['toolchain'],'build_receipt_sha256':sha(args.build_receipt),'discovery_sha256':sha(args.discovery),'scope':'Actual successful Release compiled inputs; all run entries validate files and pinned immutable fixture bytes before peer decoding.'}
 args.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
