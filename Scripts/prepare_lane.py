#!/usr/bin/env python3
"""Copy only verified repository sources/cache, never native compiled products."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--from-lane',type=Path,required=True)
    ap.add_argument('--to-lane',type=Path,required=True)
    ap.add_argument('--graph-receipt',type=Path,required=True)
    ap.add_argument('--receipt',type=Path,required=True)
    args=ap.parse_args()
    source=args.from_lane.absolute();target=args.to_lane.absolute()
    graph=json.loads(args.graph_receipt.read_text());assert graph['status']=='passed'
    assert Path(graph['scratch_path'])==source/'scratch'
    assert all(row['clean'] for row in graph['checkouts'])
    assert not target.exists() and not args.receipt.exists()
    selected=[Path('cache'),Path('scratch/repositories'),Path('scratch/checkouts'),Path('scratch/workspace-state.json')]
    before=shutil.disk_usage(target.parent if target.parent.exists() else Path.cwd())._asdict()
    target.mkdir(parents=True)
    operations=[]
    for relative in selected:
        origin=source/relative;destination=target/relative
        if not origin.exists():continue
        destination.parent.mkdir(parents=True,exist_ok=True)
        if platform.system()=='Darwin':
            argv=['cp','-cR' if origin.is_dir() else '-c',str(origin),str(destination)]
            subprocess.run(argv,check=True);operations.append(argv)
        elif origin.is_dir():shutil.copytree(origin,destination);operations.append(['shutil.copytree',str(origin),str(destination)])
        else:shutil.copy2(origin,destination);operations.append(['shutil.copy2',str(origin),str(destination)])
    assert not (target/'scratch/out').exists()
    receipt={'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':str(source),'target':str(target),
             'graph_receipt':str(args.graph_receipt),'graph_receipt_sha256':hashlib.sha256(args.graph_receipt.read_bytes()).hexdigest(),
             'operations':operations,'compiled_products_copied':False,'module_caches_copied':False,
             'before':before,'after':shutil.disk_usage(target)._asdict(),
             'note':'Source-only warm seed; independent writable outputs. Git alternates may reference preserved source repositories. Never remove their backing source while needed.'}
    args.receipt.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
