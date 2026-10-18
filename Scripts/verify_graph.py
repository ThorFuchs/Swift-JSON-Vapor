#!/usr/bin/env python3
"""Compare a genuine package lock to every SwiftPM-managed checkout."""
import argparse, hashlib, json, subprocess
from pathlib import Path
ap=argparse.ArgumentParser(); location=ap.add_mutually_exclusive_group(required=True); location.add_argument('--lane'); location.add_argument('--scratch-path',type=Path); ap.add_argument('--package',type=Path,default=Path('.')); ap.add_argument('--output',type=Path,required=True); args=ap.parse_args()
root=Path(__file__).absolute().parents[1]; scratch=args.scratch_path.absolute() if args.scratch_path else root/'.qualification/V0_5/lanes'/args.lane/'scratch'
lock=args.package.absolute()/'Package.resolved'; pins=json.loads(lock.read_text())['pins']; by_id={p['identity']:p for p in pins}
state=json.loads((scratch/'workspace-state.json').read_text())['object']['dependencies']; rows=[]
for item in state:
    identity=item['packageRef']['identity']
    if item['state']['name']!='sourceControlCheckout': continue
    pin=by_id[identity]; checkout=scratch/'checkouts'/item['subpath']
    head=subprocess.check_output(['git','-C',str(checkout),'rev-parse','HEAD'],text=True).strip()
    status=subprocess.check_output(['git','-C',str(checkout),'status','--porcelain'],text=True)
    assert head==pin['state']['revision']==item['state']['checkoutState']['revision'],identity
    assert not status,(identity,status)
    rows.append({'identity':identity,'revision':head,'version':pin['state'].get('version'),'checkout':str(checkout),'clean':True})
assert {r['identity'] for r in rows}==set(by_id)
for identity,version,revision in [('swift-json','1.5.1','0dc4e1991e8320edcbc666d4f5bac1b13e181b01'),('vapor','5.0.0-beta.4','88754c79b3bb298e2ff2765b092691aae8c757b1')]:
    if identity in by_id:
        assert by_id[identity]['state']=={'revision':revision,'version':version},identity
assert not any('yyjson' in r['identity'].lower() or 'newcodable' in r['identity'].lower() for r in rows)
report={'status':'passed','package':str(args.package.absolute()),'scratch_path':str(scratch),'lock_sha256':hashlib.sha256(lock.read_bytes()).hexdigest(),'checkout_count':len(rows),'checkouts':rows}
args.output.write_text(json.dumps(report,indent=2)+'\n'); print(json.dumps(report,indent=2))
