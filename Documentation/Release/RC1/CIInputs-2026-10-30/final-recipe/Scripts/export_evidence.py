#!/usr/bin/env python3
"""Copy an allowlist of qualification receipts/locks/source snapshots, never caches."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--evidence-dir',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    source=args.evidence_dir.absolute();output=args.output.absolute()
    assert not output.is_relative_to(source) and not output.exists()
    output.mkdir(parents=True);entries={}
    excluded={'lanes','scratch','cache','modules','python','configuration','security','.git','.build','.swiftpm',
              '__pycache__','DIAGNOSTIC_DEPENDENCIES','packet','PRESERVED'}
    for directory,names,files in os.walk(source):
        names[:]=sorted(name for name in names if name not in excluded and not name.startswith('return-stage-'))
        for name in sorted(files):
            path=Path(directory)/name;relative=path.relative_to(source)
            if not path.is_file() or path.is_symlink() or path.suffix not in {'.json','.jsonl','.log','.txt','.md','.swift','.yml'} and path.name!='Package.resolved':continue
            target=output/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
            entries[relative.as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
    root=Path(__file__).absolute().parents[1]
    for name in ['Package.resolved','Examples/VaporServer/Package.resolved']:
        path=root/name
        if path.is_file():
            target=output/'Locks'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,target)
            entries[target.relative_to(output).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
    (output/'EXPORT.json').write_text(json.dumps({'scope':'Receipts and genuine locks; no new test pass implied','files':entries},indent=2)+'\n')
    print(json.dumps({'exported_files':len(entries)},indent=2))

if __name__=='__main__':main()
