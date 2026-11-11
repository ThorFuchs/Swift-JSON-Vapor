#!/usr/bin/env python3
"""Read-only mixed-requirement composite lock/checkouts verification, not native qualification."""
import argparse,hashlib,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--package',type=Path,required=True);p.add_argument('--scratch',type=Path,required=True);p.add_argument('--snapshots',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--include-content',action='store_true');a=p.parse_args();assert not a.output.exists()
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
lock=a.package/'Package.resolved';pins=json.loads(lock.read_text())['pins'];byid={r['identity']:r for r in pins};assert len(byid)==len(pins)
rows=[]
for item in json.loads((a.scratch/'workspace-state.json').read_text())['object']['dependencies']:
 if item['state']['name']!='sourceControlCheckout':continue
 identity=item['packageRef']['identity'];checkout=a.scratch/'checkouts'/item['subpath'];pin=byid[identity]
 revision=subprocess.check_output(['git','-C',str(checkout),'rev-parse','HEAD'],text=True).strip()
 status=subprocess.run(['git','-C',str(checkout),'status','--porcelain'],capture_output=True,text=True,check=True)
 assert not status.stdout,(identity,status.stdout)
 assert revision==pin['state']['revision']==item['state']['checkoutState']['revision'],identity
 rows.append({'identity':identity,'revision':revision,'state':pin['state'],'clean':True,'status_stderr':status.stderr})
assert {r['identity'] for r in rows}==set(byid)
failures=[]
for identity,revision in [('swift-json','8557badef562cf2f059e964c113d4a7f60ecbe6c'),('vapor','88754c79b3bb298e2ff2765b092691aae8c757b1'),('swift-liquid','fb81cf4ff01f1bf098ceb5fff65638b1271294e0'),('swift-nio-ssl','322f3c2a4a21df31c84ca416bf65ee5e9059e440')]:
 if byid[identity]['state']['revision']!=revision:failures.append({'identity':identity,'expected_revision':revision,'selected_state':byid[identity]['state']})
if byid['swift-json']['state'].get('version')!='1.7.0':failures.append({'identity':'swift-json','expected_version_metadata':'1.7.0','selected_state':byid['swift-json']['state']})
assert not any('yyjson' in r['identity'] or 'newcodable' in r['identity'] for r in pins)
snapshots=json.loads(a.snapshots.read_text())
for key in ['JSONVapor','LiquidVapor']+(['Content'] if a.include_content else []):
 row=snapshots['snapshots'][key]
 for name,digest in row['files'].items():assert sha(Path(row['path'])/name)==digest,(key,name)
report={'status':'failed-baseline' if failures else 'passed-direct-identities','baseline_mismatches':failures,'managed_checkout_integrity':'passed','scope':'Actual composite lock, every clean managed checkout and unchanged frozen package input; no compile/runtime qualification or transitive acceptance','lock_sha256':sha(lock),'pin_count':len(pins),'snapshot_manifest_sha256':sha(a.snapshots),'checkouts':rows,'helper_sha256':sha(Path(__file__))}
a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'scope':report['scope'],'pin_count':len(pins),'lock_sha256':report['lock_sha256']},indent=2))

raise SystemExit(1 if failures else 0)
