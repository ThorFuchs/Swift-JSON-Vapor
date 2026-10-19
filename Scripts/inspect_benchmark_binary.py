#!/usr/bin/env python3
"""Verify actual optimized module separation and constructor/sink calls; no timing claim."""
import argparse,hashlib,json,subprocess
from pathlib import Path

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--discovery',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();d=json.loads(args.discovery.read_text());assert d['status']=='passed'
 binary=Path(d['binary']);assert sha(binary)==d['binary_sha256'];assert d['lane_context']['configuration']=='release' and d['lane_context']['instrumentation']=='none'
 core=binary.parent/'BenchmarkCore.o';assert core.is_file()
 # Discover the actual executable's per-source objects from the selected build,
 # rather than assuming SwiftPM produces a merged executable object.
 out=binary.parents[2]
 objects=sorted(out.glob('**/JSONVaporBench-*.build/Objects-normal/*/*.o'))
 source_map=json.loads((args.discovery.parent/d['source_identity']['map']).read_text())
 expected={Path(name).stem+'.o' for name in source_map if name.startswith('Tools/Benchmarks/Sources/JSONVaporBench/') and name.endswith('.swift')}
 assert {p.name for p in objects}==expected,objects
 raw=subprocess.run(['nm','-u',*[str(p) for p in objects]],capture_output=True,text=True,check=True)
 demangle=subprocess.run(['xcrun','swift-demangle'],input=raw.stdout,capture_output=True,text=True,check=True)
 imported=[line for line in demangle.stdout.splitlines() if 'BenchmarkCore.' in line]
 for name in ['constructDOM','canonicalDOM','consumeExact','consumeModel','decodeModel']:
  assert any('BenchmarkCore.'+name+'(' in line or 'BenchmarkCore.'+name+'<' in line for line in imported),name
 # Relocatable object branches contain unresolved addresses. Inspect resolved
 # call targets in the actual linked executable, alongside object imports.
 asm=subprocess.run(['otool','-tvV',str(binary)],capture_output=True,text=True,check=True)
 calls=[line.strip() for line in asm.stdout.splitlines() if ('\tbl\t' in line or '\tb\t' in line) and any(name in line for name in ['constructDOM','consumeExact','consumeModel','decodeModel','canonicalDOM'])]
 for name in ['constructDOM','canonicalDOM','consumeExact','consumeModel','decodeModel']:
  assert any(name in line for line in calls),name
 report={'status':'passed','binary':str(binary),'binary_sha256':sha(binary),'executable_objects':{str(p):sha(p) for p in objects},'core_object_sha256':sha(core),'undefined_imports_from_separate_module':imported,'optimized_call_sites':calls,'scope':'Release executable objects actually call constructors and full consumers in separately compiled BenchmarkCore. Complete semantic equality/checksum output additionally establishes observable consumption; annotation alone not used as proof. No performance sample.'}
 assert not args.output.exists();args.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':'passed','imported_core_calls':len(imported),'optimized_call_sites':len(calls)},indent=2))
if __name__=='__main__':main()
