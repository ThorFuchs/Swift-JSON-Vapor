#!/usr/bin/env python3
"""Hash and remove only a completed lane's reproducible native output tree."""
import argparse
import datetime
import fcntl
import hashlib
import json
from pathlib import Path
import shutil

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--completed-receipt',type=Path,required=True)
    ap.add_argument('--preserved-capacity-failure',action='store_true',
                    help='Explicitly preserve and reclaim a recorder-owned capacity abort before test execution')
    ap.add_argument('--preserved-compiler-failure',type=Path,
                    help='Explicitly reclaim a pre-test compiler failure after successful original-diagnostic isolation')
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--reason',required=True);args=ap.parse_args()
    receipt=json.loads(args.completed_receipt.read_text());evidence=Path(receipt['evidence_dir'])
    assert args.completed_receipt.absolute().parent==evidence
    assert sha(evidence/receipt['output'])==receipt['output_sha256']
    assert not (args.preserved_capacity_failure and args.preserved_compiler_failure)
    if args.preserved_capacity_failure or args.preserved_compiler_failure:
        if args.preserved_capacity_failure:
            assert receipt['exit_status']==125 and receipt['capacity_exhausted'] and not receipt['timed_out']
        else:
            repro=json.loads(args.preserved_compiler_failure.read_text())
            assert receipt['exit_status']==1 and not receipt['timed_out'] and not receipt['capacity_exhausted']
            assert repro['status']=='isolated' and repro['original_log_sha256']==receipt['output_sha256']
        assert 'Test run with ' not in (evidence/receipt['output']).read_text(errors='replace')
        for phase in ['source_before','source_after']:
            mapping=json.loads((evidence/receipt[phase]['map']).read_text())
            assert hashlib.sha256(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode()).hexdigest()==receipt[phase]['identity_sha256']
        assert (evidence/receipt['toolchain']).is_file()
    else:
        assert receipt['exit_status']==0 and not receipt['timed_out'],'Failed lanes require an explicit preserved capacity-failure decision'
    scratch=Path(receipt['lane_paths']['scratch']);target=scratch/'out'
    assert target.is_dir() and not target.is_symlink() and target.name=='out' and scratch.name=='scratch'
    context=json.loads((scratch.parent/'LANE.json').read_text());assert context==receipt['lane_context']
    assert not args.output.exists()
    with (evidence/'wave.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        before=shutil.disk_usage(target)._asdict()
        files={p.relative_to(target).as_posix():sha(p) for p in sorted(target.rglob('*')) if p.is_file() and not p.is_symlink()}
        assert not any(Path(name).name=='Package.resolved' for name in files),'Preserve a genuine lock before any cleanup'
        hashes=args.output.with_name(args.output.stem+'-hashes.json')
        hashes.write_text(json.dumps(files,indent=2)+'\n')
        shutil.rmtree(target)
        result={'status':'completed','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
                'reason':args.reason,'exact_removed_paths':[str(target)],'removed_file_count':len(files),
                'removed_hash_map':str(hashes),'removed_hash_map_sha256':sha(hashes),
                'completed_receipt':str(args.completed_receipt),'completed_receipt_sha256':sha(args.completed_receipt),
                'preserved_capacity_failure':args.preserved_capacity_failure,
                'preserved_compiler_failure_reproducer':{'path':str(args.preserved_compiler_failure),'sha256':sha(args.preserved_compiler_failure)} if args.preserved_compiler_failure else None,
                'source_locks_checkouts_caches_and_other_projects_untouched':True,
                'before':before,'after':shutil.disk_usage(scratch)._asdict()}
        args.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
