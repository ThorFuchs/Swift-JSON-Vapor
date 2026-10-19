#!/usr/bin/env python3
"""Return frozen V3 source/history/evidence; verify fresh extraction and applied patches twice."""
import argparse,datetime,hashlib,json,os,shutil,subprocess,sys,tempfile,zipfile
from pathlib import Path
ROOT=Path(__file__).absolute().parents[1];OUT=ROOT/'.qualification/V3';DOC=ROOT/'Documentation/Qualification/V3'
BASE='583f155c42ae8fa668777ffdde450395efa5f711';MAIN='27d1b689ee3dab95c64eefb0faa32d29c5441c58';LOCK='39c1d6ce9303f163552975b79685861f0a95e165967e4413ba6c555e98faa1d6'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,r):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(r,indent=2)+'\n')
def command(argv,cwd=ROOT):
 p=subprocess.run(argv,cwd=cwd,capture_output=True,text=True);assert p.returncode==0,{'argv':argv,'exit_status':p.returncode,'stdout':p.stdout,'stderr':p.stderr};return p.stdout+p.stderr
def git(*args,cwd=ROOT):return command(['git',*args],cwd)
def hashes(folder):return {p.relative_to(folder).as_posix():sha(p) for p in sorted(folder.rglob('*')) if p.is_file() and '.git' not in p.relative_to(folder).parts}
def verify_manifest(folder):
 entries={}
 for line in (folder/'MANIFEST.sha256').read_text().splitlines():
  digest,name=line.split('  ',1);p=Path(name);assert not p.is_absolute() and '..' not in p.parts and name not in entries;assert sha(folder/p)==digest,name;entries[name]=digest
 actual=hashes(folder);actual.pop('MANIFEST.sha256',None);assert entries==actual;return len(entries)
def manifest(folder):
 entries=hashes(folder);entries.pop('MANIFEST.sha256',None);(folder/'MANIFEST.sha256').write_text(''.join(d+'  '+n+'\n' for n,d in entries.items()));return verify_manifest(folder)
def verify_source(folder,state):
 source=folder/'SRC/Swift-JSON-Vapor';expected=read(folder/'SRC/source-sha256.json');assert hashes(source)==expected
 inner=verify_manifest(source);static=command([sys.executable,'Scripts/check_bootstrap.py'],source);assert 'PASS' in static
 bundle=folder/'SRC/qualification.bundle';verification=git('bundle','verify',str(bundle));patches=[]
 with tempfile.TemporaryDirectory(prefix='v3-bundle-check-',dir=OUT) as d:
  checkout=Path(d)/'checkout';git('clone','--quiet','--branch',state['branch'],str(bundle),str(checkout));assert git('rev-parse','HEAD',cwd=checkout).strip()==state['final_sha'];assert hashes(checkout)==expected
  for ref,revision in state['baseline_maintainer_refs'].items():
   local=ref.replace('refs/heads/','refs/remotes/origin/',1) if ref.startswith('refs/heads/') else ref
   if local.startswith('refs/remotes/origin/'):
    assert git('rev-parse',local,cwd=checkout).strip()==revision
  for base,name in [(state['initial_import_sha'],'source.patch'),(BASE,'v3.patch')]:
   assert (folder/'SRC'/name).read_bytes()==subprocess.check_output(['git','diff','--binary',base,state['final_sha']],cwd=checkout)
   target=Path(d)/name;git('clone','--quiet','--no-checkout',str(bundle),str(target));git('checkout','--quiet','--detach',base,cwd=target);git('apply','--index',str(folder/'SRC'/name),cwd=target);assert git('write-tree',cwd=target).strip()==state['final_tree'];patches.append({'patch':name,'base':base,'result_tree':state['final_tree'],'status':'passed'})
 return {'status':'passed','source_files_verified':len(expected),'inner_manifest_entries':inner,'bundle_sha256':sha(bundle),'bundle_verification':verification,'patches':patches,'static_check':static,'bundle_checkout_matches_source':True}
def verify_evidence(folder):
 logs=folder/'LOGS';source=folder/'SRC/Swift-JSON-Vapor'
 result=command([sys.executable,'Scripts/audit_v3.py','--source',str(source),'--evidence',str(logs),'--portable','--output',str(folder/'portable-audit.pending.json')],source)
 portable=read(folder/'portable-audit.pending.json');(folder/'portable-audit.pending.json').unlink();assert portable['status']=='passed' and portable['disposition']=='CONDITIONAL' and portable['observed_native_raw_rows']==0 and portable['test_only_cases']==41
 assert read(folder/'BENCHMARK/STATUS.json')['accepted_native_timing_rows']==0
 assert read(folder/'V1_CARRY_FORWARD.json')['new_V1_native_executions']==0
 packet=next((folder/'INPUTS').glob('*V2-Review-and-V3*zip'));assert sha(packet)==read(source/'Documentation/Qualification/V3/BASELINE.json')['packet_sha256']
 with zipfile.ZipFile(packet) as z:
  assert z.testzip() is None
  names=[n for n in z.namelist() if n.endswith('Swift-JSON-Vapor-V2-Return-2026-10-18.zip')];assert len(names)==1
  assert hashlib.sha256(z.read(names[0])).hexdigest()=='b78b09ba197cfabc768c68bc08042d3aaad4590bed48e565c1a2999f77f1ecd8'
 return portable['commands']

def zip_stage(stage,path):
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for p in sorted(stage.rglob('*')):
   if p.is_file():z.write(p,p.relative_to(stage).as_posix())
def verify_archive(path,state,preflight=False):
 with zipfile.ZipFile(path) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
  for name in z.namelist():assert not Path(name).is_absolute() and '..' not in Path(name).parts
  with tempfile.TemporaryDirectory(prefix='v3-extraction-',dir=OUT) as d:
   folder=Path(d);z.extractall(folder)
   # Preserve immutable Unix receipt modes for content-addressed validation.
   for info in z.infolist():
    if not info.is_dir():(folder/info.filename).chmod((info.external_attr>>16)&0o777)
   count=verify_manifest(folder);source=verify_source(folder,state);commands=verify_evidence(folder);matrix=read(folder/'TEST_MATRIX.json')
   assert matrix['disposition']=='CONDITIONAL' and len(matrix['cases'])==21 and matrix['gates']['G5']=='passed'
   for r in matrix['cases']:
    for evidence in r['evidence']:assert (folder/evidence).is_file(),evidence
   if preflight:assert read(folder/'LOGS/archive-extraction-preflight.json')['status']=='passed'
   return {'status':'passed','archive_sha256':sha(path),'archive_bytes':path.stat().st_size,'crc':'passed','outer_manifest_entries':count,'source_bundle_patch':source,'command_receipts':len(commands),'retained_failed_commands':sum(r['exit_status']!=0 for r in commands),'case_rows':21,'timing_rows':0,'disposition':'CONDITIONAL'}
def copy_evidence(logs):
 for directory,names,files in os.walk(OUT):
  names[:]=sorted(n for n in names if n not in {'lanes','packet','development','__pycache__'} and not n.startswith(('return-stage-','v3-extraction-','v3-bundle-check-')))
  for name in sorted(files):
   p=Path(directory)/name
   if name in {'wave.lock','archive-verification.json','return-candidate.zip','return-final.zip'}:continue
   target=logs/p.relative_to(OUT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--date',default='2026-10-19');args=ap.parse_args();datetime.date.fromisoformat(args.date)
 destination=ROOT/('Swift-JSON-Vapor-V3-Return-'+args.date+'.zip');assert not destination.exists() and not git('status','--porcelain')
 assert git('branch','--show-current').strip()=='codex/v3-benchmark-evidence';baseline=read(DOC/'BASELINE.json');refs={}
 for line in baseline['refs'].splitlines():
  revision,ref=line.split(' ',1)
  if ref.startswith(('refs/heads/','refs/remotes/','refs/tags/')):assert git('rev-parse',ref).strip()==revision;refs[ref]=revision
 assert git('rev-parse','main').strip()==git('rev-parse','origin/main').strip()==MAIN
 assert not git('diff',BASE,'HEAD','--','Sources','Tests','Package.swift','Package.resolved','Examples','.github');assert read(OUT/'native-evidence-audit.json')['status']=='passed'
 stage=Path(tempfile.mkdtemp(prefix='return-stage-',dir=OUT));logs=stage/'LOGS';logs.mkdir();source=stage/'SRC/Swift-JSON-Vapor'
 for name in ['RETURN.md','API_DIFF.md','ERROR_POLICY.md','PLATFORM_MATRIX.md','BENCHMARK_REPORT.md','REPRODUCING.md','CLEANUP.md','V1_CARRY_FORWARD.json']:
  shutil.copy2(DOC/name,stage/name)
 for name in filter(None,git('ls-files','-z').split('\0')):
  p=ROOT/name;assert p.is_file() and not p.is_symlink();target=source/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
 write(stage/'SRC/source-sha256.json',hashes(source));initial=read(ROOT/'Documentation/Qualification/BASELINE_FREEZE.json')['base_sha']
 for base,name in [(initial,'source.patch'),(BASE,'v3.patch')]: (stage/'SRC'/name).write_bytes(subprocess.check_output(['git','diff','--binary',base,'HEAD'],cwd=ROOT))
 git('bundle','create',str(stage/'SRC/qualification.bundle'),'--all');copy_evidence(logs)
 packet=Path('/Users/thorfuchs/Downloads/Swift-JSON-Vapor-V2-Review-and-V3-Codex-Packet-2026-10-19.zip');assert sha(packet)==baseline['packet_sha256'];inputs=stage/'INPUTS';inputs.mkdir();shutil.copy2(packet,inputs/packet.name)
 write(inputs/'PROVENANCE.json',{'packet_sha256':sha(packet),'authority':'Latest user-authorized V3 packet and narrowed wave scope; accepted V2 ZIP contained verbatim. Historical evidence is not a new execution.'})
 state={'branch':'codex/v3-benchmark-evidence','initial_import_sha':initial,'accepted_v2':BASE,'final_sha':git('rev-parse','HEAD').strip(),'final_tree':git('rev-parse','HEAD^{tree}').strip(),'baseline_maintainer_refs':refs,'all_local_refs':git('show-ref'),'git_status_porcelain':'','root_lock_sha256':LOCK,'locks':{n:d for n,d in hashes(source).items() if n.endswith('Package.resolved')},'remote_writes':[],'upstream_edits':[],'pin_deployment_toolchain_changes':False,'CI_enabled_or_dispatched':False,'shipping_changes':False,'release_approved':False,'disposition':'CONDITIONAL'};write(stage/'REPO_STATE.json',state)
 for args_,name in [(['show-ref'],'git-ref-state.log'),(['status','--short','--branch'],'git-status.log'),(['log','--all','--decorate','--format=fuller'],'git-log.log'),(['reflog','--all','--date=iso'],'git-reflog.log'),(['diff','--stat',BASE,'HEAD'],'git-diff-stat.log')]: (logs/name).write_text(git(*args_))
 matrix=read(DOC/'TEST_MATRIX.json');matrix['execution_status']='executed-and-archive-verified';matrix['gates']['G5']='passed';last=next(r for r in matrix['cases'] if r['id']=='V3-20');last['status']='passed';last['note']='Fresh source, complete bundle checkout, cumulative and V3 patches to final tree, CRC, inner/outer manifests and two extracted archive checks executed.';last['evidence']+=['LOGS/archive-stage-verification.json','LOGS/archive-extraction-preflight.json'];write(stage/'TEST_MATRIX.json',matrix)
 (stage/'RETURN.md').write_text((stage/'RETURN.md').read_text().replace('Packaging status: pending final archive verification.','Packaging status: source/bundle/patch identities, manifests and fresh extraction verification passed; outer TEST_MATRIX.json records completed G5.'))
 bench=stage/'BENCHMARK';bench.mkdir()
 for p in [ROOT/'Tools/Benchmarks/Fixtures/UPSTREAM.json',ROOT/'Tools/Benchmarks/Fixtures/IDENTITIES.json',ROOT/'Tools/Benchmarks/Fixtures/VERIFIED.json',ROOT/'Tools/Benchmarks/MODEL.md',ROOT/'Tools/Benchmarks/MODEL_COVERAGE.json',ROOT/'Tools/Benchmarks/OPTIONS.json',ROOT/'Tools/Benchmarks/Package.resolved',OUT/'CORRECTNESS.jsonl',OUT/'RUN_INPUTS.json',OUT/'MISMATCHES.json']:
  shutil.copy2(p,bench/p.name)
 shutil.copytree(OUT/'FROZEN',bench/'FROZEN');shutil.copytree(OUT/'MEASUREMENT',bench/'MEASUREMENT')
 write(bench/'STATUS.json',{'correctness':'passed','eligible_work_peer_pairs':13,'mismatch_witnesses':2,'test_only_validation_cases':41,'measurement':'not-run','accepted_native_timing_rows':0,'observed_native_timing_rows':0,'measurement_admission_attempts':1,'reasons':read(OUT/'MEASUREMENT/STATUS.json')['reasons'],'NewCodable':'not-run','historical_reproduction':'not-established; local Twitter DTO','test_only_namespace':'LOGS/TEST_ONLY contains synthetic literal durations and fabricated host records, never performance evidence','large_fixture_bytes':'excluded; exact acquisition recipe/identities retained'})

 commands=verify_evidence(stage);write(logs/'COMMAND_INDEX.json',{'scope':'V3 recorder commands; test-only durations remain in TEST_ONLY and are not native timings','commands':commands});write(logs/'archive-stage-verification.json',verify_source(stage,state))
 write(logs/'packaging-command.json',{'argv':[sys.executable,*sys.argv],'cwd':str(ROOT),'script_sha256':sha(Path(__file__)),'python_version':sys.version,'git_version':git('--version').strip(),'final_commit':state['final_sha'],'method':'Stage source/bundle/two patches and evidence; verify source; candidate ZIP extraction and verification; add completed receipt; final ZIP independently extract and verify; install requested filename.'})
 placeholder=logs/'archive-extraction-preflight.json';write(placeholder,{'status':'pending'});manifest(stage);candidate=OUT/'return-candidate.zip';zip_stage(stage,candidate);preflight=verify_archive(candidate,state);preflight['scope']='Candidate before adding this completed receipt; final independently reverified';write(placeholder,preflight)
 manifest(stage);final_path=OUT/'return-final.zip';zip_stage(stage,final_path);final=verify_archive(final_path,state,True)
 assert not git('status','--porcelain') and git('rev-parse','main').strip()==MAIN;os.replace(final_path,destination);final.update(archive=str(destination),final_sha=state['final_sha'],final_tree=state['final_tree'],final_zip_own_hash_is_external=True);write(OUT/'archive-verification.json',final);print(json.dumps(final,indent=2))
if __name__=='__main__':main()
