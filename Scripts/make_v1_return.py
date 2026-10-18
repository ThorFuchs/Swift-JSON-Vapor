#!/usr/bin/env python3
"""Freeze verified local V1 evidence into a complete, extracted-and-tested return ZIP."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT=Path(__file__).absolute().parents[1]
OUT=ROOT/'.qualification/V1'
DOSSIER=ROOT/'Documentation/Qualification/V1'
ACCEPTED='1f6bd787680e843e853cf44283dafdbf640ff74a'
MAIN='27d1b689ee3dab95c64eefb0faa32d29c5441c58'
LOCK='39c1d6ce9303f163552975b79685861f0a95e165967e4413ba6c555e98faa1d6'
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()
def read(path):return json.loads(path.read_text())
def write(path,value):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(value,indent=2)+'\n')
def command(argv,cwd=ROOT):
    p=subprocess.run(argv,cwd=cwd,capture_output=True,text=True)
    assert p.returncode==0,{'argv':argv,'cwd':str(cwd),'code':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
    return p.stdout,p.stderr
def git(*args,cwd=ROOT):return command(['git',*args],cwd)[0]
def hashes(folder):return {p.relative_to(folder).as_posix():sha(p) for p in sorted(folder.rglob('*')) if p.is_file() and '.git' not in p.relative_to(folder).parts}
def verify_manifest(folder):
    entries={}
    for line in (folder/'MANIFEST.sha256').read_text().splitlines():
        digest,name=line.split('  ',1);p=Path(name)
        assert not p.is_absolute() and '..' not in p.parts and name not in entries
        assert sha(folder/name)==digest,name;entries[name]=digest
    actual=hashes(folder);actual.pop('MANIFEST.sha256',None);assert entries==actual
    return len(entries)
def manifest(folder):
    entries=hashes(folder);entries.pop('MANIFEST.sha256',None)
    (folder/'MANIFEST.sha256').write_text(''.join(digest+'  '+name+'\n' for name,digest in entries.items()))
    return verify_manifest(folder)
def zip_stage(stage,path):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(stage.rglob('*')):
            if p.is_file():z.write(p,p.relative_to(stage).as_posix())
def verify_source(folder,state):
    source=folder/'SRC/Swift-JSON-Vapor';expected=read(folder/'SRC/source-sha256.json')
    assert hashes(source)==expected
    inner=verify_manifest(source);static,_=command([sys.executable,'Scripts/check_bootstrap.py'],source)
    assert 'PASS' in static
    bundle=folder/'SRC/qualification.bundle';a,b=command(['git','bundle','verify',str(bundle)])
    patches=[]
    with tempfile.TemporaryDirectory(prefix='v1-bundle-check-',dir=OUT) as directory:
        checkout=Path(directory)/'checkout';git('clone','--quiet','--branch',state['branch'],str(bundle),str(checkout))
        assert git('rev-parse','HEAD',cwd=checkout).strip()==state['final_sha']
        assert hashes(checkout)==expected
        assert git('rev-parse','refs/remotes/origin/main',cwd=checkout).strip()==MAIN
        for base,name in [(state['initial_import_sha'],'source.patch'),(state['v0_sha'],'v0_5-and-v1.patch'),(ACCEPTED,'v1.patch')]:
            assert (folder/'SRC'/name).read_bytes()==subprocess.check_output(['git','diff','--binary',base,state['final_sha']],cwd=checkout)
            target=Path(directory)/name;git('clone','--quiet','--no-checkout',str(bundle),str(target))
            git('checkout','--quiet','--detach',base,cwd=target)
            git('apply','--index',str(folder/'SRC'/name),cwd=target)
            tree=git('write-tree',cwd=target).strip();assert tree==state['final_tree']
            patches.append({'patch':name,'base':base,'result_tree':tree,'status':'passed'})
    return {'status':'passed','source_files_verified':len(expected),'inner_manifest_entries':inner,'bundle_sha256':sha(bundle),
            'bundle_checkout_matches_source':True,'patches':patches,'static_check':static,'bundle_verification':a+b}
def verify_receipts(folder):
    logs=folder/'LOGS';audit=read(logs/'native-evidence-audit.json');assert audit['status']=='passed'
    rows=[]
    for path in sorted(logs.glob('*.json')):
        receipt=read(path)
        if not isinstance(receipt,dict) or 'requested_argv' not in receipt:continue
        assert sha(logs/receipt['output'])==receipt['output_sha256']
        assert (logs/receipt['toolchain']).is_file()
        for phase in ['source_before','source_after']:
            mapping=read(logs/receipt[phase]['map'])
            assert hashlib.sha256(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode()).hexdigest()==receipt[phase]['identity_sha256']
        rows.append({'receipt':path.name,'exit_status':receipt['exit_status']})
    assert rows and any(row['exit_status']!=0 for row in rows),'Retain failed commands'
    for row in audit['compilation_inputs_verified']:
        for name,digest in row['verified_final_input_hashes'].items():assert sha(folder/'SRC/Swift-JSON-Vapor'/name)==digest
    assert sha(folder/'SRC/Swift-JSON-Vapor/Package.resolved')==LOCK
    http=read(logs/'HTTP-MAC/HTTP_RECEIPTS.json');assert http['status']=='passed' and len(http['receipts'])==60
    assert sha(logs/'HTTP-MAC'/http['server_log'])==http['server_log_sha256']
    return rows
def verify_archive(path,state,preflight=False):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        assert len(z.namelist())==len(set(z.namelist()))
        for name in z.namelist():assert not Path(name).is_absolute() and '..' not in Path(name).parts
        with tempfile.TemporaryDirectory(prefix='v1-extraction-',dir=OUT) as directory:
            folder=Path(directory);z.extractall(folder);count=verify_manifest(folder)
            source=verify_source(folder,state);rows=verify_receipts(folder)
            matrix=read(folder/'TEST_MATRIX.json')
            assert matrix['disposition']=='CONDITIONAL' and len(matrix['cases'])==28
            assert next(row for row in matrix['cases'] if row['id']=='V1-27')['status']=='passed'
            for row in matrix['cases']:
                for evidence in row['evidence']:assert (folder/evidence).is_file(),evidence
            if preflight:assert read(folder/'LOGS/archive-extraction-preflight.json')['status']=='passed'
            return {'status':'passed','archive_sha256':sha(path),'archive_bytes':path.stat().st_size,'crc':'passed',
                    'outer_manifest_entries':count,'source_bundle_patch':source,'command_receipts':len(rows),
                    'retained_failed_commands':sum(row['exit_status']!=0 for row in rows),'case_rows':28,'disposition':'CONDITIONAL'}
def copy_evidence(logs):
    excluded={'lanes','DIAGNOSTIC_DEPENDENCIES','packet','PRESERVED'}
    for directory,names,files in os.walk(OUT):
        names[:]=sorted(n for n in names if n not in excluded and not n.startswith(('return-stage-','v1-extraction-','v1-bundle-check-')) and n not in {'modules','__pycache__'})
        for name in sorted(files):
            p=Path(directory)/name
            if p.suffix not in {'.json','.jsonl','.log','.txt','.md','.swift','.html','.yml'}:continue
            if p.name=='archive-verification.json':continue
            target=logs/p.relative_to(OUT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--date',default='2026-10-18');args=ap.parse_args();datetime.date.fromisoformat(args.date)
    destination=ROOT/('Swift-JSON-Vapor-V1-Return-'+args.date+'.zip');assert not destination.exists()
    assert not git('status','--porcelain'),'Commit final source before packaging'
    branch=git('branch','--show-current').strip();assert branch=='codex/v1-portability-safety'
    assert git('rev-parse','main').strip()==git('rev-parse','origin/main').strip()==MAIN
    baseline=read(DOSSIER/'BASELINE.json')
    for line in baseline['refs'].splitlines():
        revision,reference=line.split(' ',1)
        if reference.startswith(('refs/heads/','refs/remotes/','refs/tags/')):
            assert git('rev-parse',reference).strip()==revision,reference
    git('merge-base','--is-ancestor',ACCEPTED,'HEAD')
    assert not git('diff',ACCEPTED,'HEAD','--','Package.swift','Package.resolved','Sources','Tests','Examples','Tools/Benchmarks')
    assert read(OUT/'native-evidence-audit.json')['status']=='passed'
    stage=Path(tempfile.mkdtemp(prefix='return-stage-',dir=OUT));logs=stage/'LOGS';logs.mkdir()
    for name in ['RETURN.md','API_DIFF.md','ERROR_POLICY.md','PLATFORM_MATRIX.md','CI_PREPARATION.md','CLEANUP_AND_BLOCKERS.md','REPRODUCING.md']:
        shutil.copy2(DOSSIER/name,stage/name)
    checkout=stage/'SRC/Swift-JSON-Vapor'
    for name in filter(None,git('ls-files','-z').split('\0')):
        p=ROOT/name;assert p.is_file() and not p.is_symlink()
        target=checkout/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
    write(stage/'SRC/source-sha256.json',hashes(checkout))
    initial=read(ROOT/'Documentation/Qualification/BASELINE_FREEZE.json')['base_sha'];v0='130e145ca7d1bf784f86059d192f00a12e4e8cea'
    for base,name in [(initial,'source.patch'),(v0,'v0_5-and-v1.patch'),(ACCEPTED,'v1.patch')]:
        (stage/'SRC'/name).write_bytes(subprocess.check_output(['git','diff','--binary',base,'HEAD'],cwd=ROOT))
    git('bundle','create',str(stage/'SRC/qualification.bundle'),'--all')
    copy_evidence(logs)
    shutil.copytree(OUT/'PRESERVED/NativePublicConsumer',stage/'SRC/AcceptedV0_5PublicConsumer')
    preserved=stage/'PRESERVED';preserved.mkdir()
    for name in ['Swift-JSON-Vapor-V0_5-Return-2026-10-18.zip','V0_5-raw-evidence.tar.gz']:
        shutil.copy2(OUT/'PRESERVED'/name,preserved/name)
    if (OUT/'PRESERVED/removed-cache-locks').exists():shutil.copytree(OUT/'PRESERVED/removed-cache-locks',preserved/'removed-cache-locks')
    packet=Path('/Users/thorfuchs/Downloads/Swift-JSON-Vapor-V0_5-Review-and-V1-Codex-Packet-2026-10-18.zip')
    assert sha(packet)==read(DOSSIER/'BASELINE.json')['packet_sha256']
    inputs=stage/'INPUTS';inputs.mkdir();shutil.copy2(packet,inputs/packet.name)
    write(inputs/'PROVENANCE.json',{'packet_sha256':sha(packet),'authority':'User-authorized V1 brief. Supplied and accepted V0.5 results remain historical. Only LOGS V1 commands establish fresh execution.'})
    refs={line.split(' ',1)[1]:line.split(' ',1)[0] for line in git('show-ref').splitlines()}
    state={'branch':branch,'initial_import_sha':initial,'v0_sha':v0,'accepted_v0_5':ACCEPTED,'final_sha':git('rev-parse','HEAD').strip(),
           'final_tree':git('rev-parse','HEAD^{tree}').strip(),'main_sha':MAIN,'origin_main_sha':MAIN,'preserved_refs':refs,'git_status_porcelain':'',
           'root_lock_sha256':LOCK,'locks':{name:digest for name,digest in hashes(checkout).items() if name.endswith('Package.resolved')},
           'accepted_public_consumer_lock_sha256':sha(stage/'SRC/AcceptedV0_5PublicConsumer/Package.resolved'),
           'remote_writes':[],'upstream_edits':[],'pin_or_deployment_changes':False,'release_approved':False,'disposition':'CONDITIONAL'}
    write(stage/'REPO_STATE.json',state)
    for arguments,name in [(['show-ref'],'git-ref-state.log'),(['status','--short','--branch'],'git-status.log'),(['log','--all','--decorate','--format=fuller'],'git-log.log'),(['reflog','--all','--date=iso'],'git-reflog.log'),(['diff','--stat',ACCEPTED,'HEAD'],'git-diff-stat.log')]:
        (logs/name).write_text(git(*arguments))
    matrix=read(DOSSIER/'TEST_MATRIX.json');matrix['execution_status']='executed-and-archive-verified';matrix['gates']['G5']='passed'
    row=next(row for row in matrix['cases'] if row['id']=='V1-27');row['status']='passed';row['note']='Fresh source, complete bundle checkout, three patches to final tree, CRC, manifests and extracted archive checks executed; final ZIP is independently reverified before installation.'
    row['evidence']+=['LOGS/archive-stage-verification.json','LOGS/archive-extraction-preflight.json'];write(stage/'TEST_MATRIX.json',matrix)
    (stage/'RETURN.md').write_text((stage/'RETURN.md').read_text().replace('Packaging status: pending final archive verification.','Packaging status: final source/bundle/patch and fresh extracted-archive verification passed; outer TEST_MATRIX.json records completed G5.'))
    benchmark=stage/'BENCHMARK';benchmark.mkdir();shutil.copy2(ROOT/'Tools/Benchmarks/Fixtures/UPSTREAM.json',benchmark/'UPSTREAM.json')
    write(benchmark/'STATUS.json',{'status':'not-run','wave':'V2','fixture_acquisition':'not-run','Foundation':'not-run','Swift-JSON':'not-run','YYJSON':'not-run','NewCodable':'not-run; independently pinned and compiled adapter required','timing_receipts':0,'historical_vapor_3598_reported_as_local':False})
    rows=verify_receipts(stage);write(logs/'COMMAND_INDEX.json',{'scope':'Fresh V1 recorder commands; failures retained','commands':rows})
    result=verify_source(stage,state);write(logs/'archive-stage-verification.json',result)
    write(logs/'packaging-command.json',{'argv':[sys.executable,*sys.argv],'cwd':str(ROOT),'script_sha256':sha(Path(__file__)),'python_version':sys.version,'git_version':git('--version').strip(),'final_commit':state['final_sha'],'method':'Stage source/bundle/three patches; verify; ZIP candidate; freshly extract and verify; retain receipt; regenerate final ZIP; freshly extract and verify again; install requested filename.'})
    placeholder=logs/'archive-extraction-preflight.json';write(placeholder,{'status':'pending'})
    manifest(stage);candidate=OUT/'return-candidate.zip';zip_stage(stage,candidate)
    preflight=verify_archive(candidate,state);preflight['scope']='Candidate before adding this completed receipt; final archive independently extracted and reverified';write(placeholder,preflight)
    manifest(stage);final_temp=OUT/'return-final.zip';zip_stage(stage,final_temp);final=verify_archive(final_temp,state,True)
    assert not git('status','--porcelain') and git('rev-parse','main').strip()==git('rev-parse','origin/main').strip()==MAIN
    os.replace(final_temp,destination);final.update(archive=str(destination),final_sha=state['final_sha'],final_tree=state['final_tree'],final_zip_own_hash_is_external=True,stage=str(stage))
    write(OUT/'archive-verification.json',final);print(json.dumps(final,indent=2))
if __name__=='__main__':main()
