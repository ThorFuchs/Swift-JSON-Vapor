#!/usr/bin/env python3
"""Freeze a clean local topic branch into the V0.5 return; no remote operations.

Stage, bundle, patch and extracted-archive checks must pass before the final ZIP
name is installed. A candidate extraction receipt is included inside the final
ZIP; its final self-hash is reported outside to avoid a recursive hash claim.
"""
from __future__ import annotations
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

ROOT = Path(__file__).absolute().parents[1]
OUT = ROOT / '.qualification/V0_5'
DOSSIER = ROOT / 'Documentation/Qualification/V0_5'

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path): return json.loads(path.read_text())
def write(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2)+'\n')
def command(argv, cwd=ROOT):
    result = subprocess.run(argv,cwd=cwd,capture_output=True,text=True)
    if result.returncode:
        raise RuntimeError(json.dumps({'argv':argv,'cwd':str(cwd),'exit_status':result.returncode,
                                       'stdout':result.stdout,'stderr':result.stderr}))
    return result.stdout, result.stderr
def git(*args, cwd=ROOT): return command(['git',*args],cwd)[0]
def hashes(folder):
    return {p.relative_to(folder).as_posix():sha(p) for p in sorted(folder.rglob('*'))
            if p.is_file() and '.git' not in p.relative_to(folder).parts}
def verify_manifest(folder, name='MANIFEST.sha256'):
    entries = {}
    for line in (folder/name).read_text().splitlines():
        digest, relative = line.split('  ',1)
        path = Path(relative)
        assert not path.is_absolute() and '..' not in path.parts
        assert relative not in entries and sha(folder/relative)==digest, relative
        entries[relative]=digest
    actual = hashes(folder); actual.pop(name,None)
    assert actual == entries, 'Manifest omits or adds files'
    return len(entries)
def manifest(stage):
    entries = hashes(stage); entries.pop('MANIFEST.sha256',None)
    (stage/'MANIFEST.sha256').write_text(''.join(digest+'  '+name+'\n' for name,digest in entries.items()))
    return verify_manifest(stage)
def zip_stage(stage, destination):
    with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for path in sorted(stage.rglob('*')):
            if path.is_file(): archive.write(path,path.relative_to(stage).as_posix())
def verify_source_bundle_patch(folder, state):
    source=folder/'SRC/Swift-JSON-Vapor'; expected=read(folder/'SRC/source-sha256.json')
    assert hashes(source)==expected
    inner=verify_manifest(source)
    stdout,stderr=command([sys.executable,'Scripts/check_bootstrap.py'],source)
    assert 'PASS' in stdout
    bundle=folder/'SRC/qualification.bundle'
    bundle_stdout,bundle_stderr=command(['git','bundle','verify',str(bundle)])
    results=[]
    with tempfile.TemporaryDirectory(prefix='v05-bundle-check-',dir=OUT) as directory:
        checkout=Path(directory)/'checkout'
        git('clone','--quiet','--branch',state['branch'],str(bundle),str(checkout))
        assert git('rev-parse','HEAD',cwd=checkout).strip()==state['final_sha']
        assert git('rev-parse','HEAD^{tree}',cwd=checkout).strip()==state['final_tree']
        assert hashes(checkout)==expected, 'Bundle checkout differs from full source'
        assert git('rev-parse','refs/remotes/origin/main',cwd=checkout).strip()==state['main_sha']
        for label,base,patch in [('cumulative',state['initial_import_sha'],'source.patch'),
                                 ('v0_5',state['v0_sha'],'v0_5.patch')]:
            expected_patch=subprocess.check_output(['git','diff','--binary',base,state['final_sha']],cwd=checkout)
            assert (folder/'SRC'/patch).read_bytes()==expected_patch
            apply_checkout=Path(directory)/label
            git('clone','--quiet','--no-checkout',str(bundle),str(apply_checkout))
            git('checkout','--quiet','--detach',base,cwd=apply_checkout)
            git('apply','--index',str(folder/'SRC'/patch),cwd=apply_checkout)
            tree=git('write-tree',cwd=apply_checkout).strip()
            assert tree==state['final_tree'], (label,tree)
            results.append({'patch':patch,'base':base,'result_tree':tree,'status':'passed'})
    return {'status':'passed','source_files_verified':len(expected),'inner_manifest_entries':inner,
            'bundle_sha256':sha(bundle),'bundle_checkout_matches_source':True,'patches':results,
            'static_check_stdout':stdout,'static_check_stderr':stderr,
            'bundle_verification_stdout':bundle_stdout,'bundle_verification_stderr':bundle_stderr}
def verify_receipts(stage):
    rows=[]
    for path in sorted((stage/'LOGS').glob('*.json')):
        receipt=read(path)
        if not isinstance(receipt,dict) or 'requested_argv' not in receipt: continue
        assert sha(stage/'LOGS'/receipt['output'])==receipt['output_sha256'],path
        assert (stage/'LOGS'/receipt['toolchain']).is_file()
        for phase in ['source_before','source_after']:
            mapping=read(stage/'LOGS'/receipt[phase]['map'])
            identity=hashlib.sha256(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode()).hexdigest()
            assert identity==receipt[phase]['identity_sha256'],path
        rows.append({'receipt':path.name,'exit_status':receipt['exit_status']})
    assert rows and any(row['exit_status']!=0 for row in rows), 'Retain failures as well as passes'
    audit=read(stage/'LOGS/native-evidence-audit.json'); assert audit['status']=='passed'
    source=stage/'SRC/Swift-JSON-Vapor'
    for audited in audit['compilation_inputs_verified']:
        receipt=read(stage/'LOGS'/audited['receipt'])
        for phase in ['source_before','source_after']:
            mapping=read(stage/'LOGS'/receipt[phase]['map'])
            for name,digest in mapping.items():
                if name.startswith(('Sources/','Tests/')) and name.endswith('.swift'):
                    assert sha(source/name)==digest,(audited['receipt'],name)
    consumer=stage/'SRC/NativePublicConsumer'
    consumer_run=read(stage/'LOGS/g2-public-consumer-run.json')
    consumer_map=read(stage/'LOGS'/consumer_run['source_after']['map'])
    for name,digest in hashes(consumer).items():
        assert consumer_map['@package/'+name]==digest,name
    assert sha(source/'Package.resolved')==state_lock(stage)
    http=read(stage/'LOGS/HTTP_RECEIPTS.json')
    assert sha(stage/'LOGS'/http['server_log'])==http['server_log_sha256']
    assert http['status']=='passed' and len(http['receipts'])==60
    return rows
def state_lock(stage): return read(stage/'REPO_STATE.json')['root_lock']['sha256']
def verify_archive(path, state, require_preflight=False):
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None
        for name in archive.namelist():
            p=Path(name); assert not p.is_absolute() and '..' not in p.parts
        with tempfile.TemporaryDirectory(prefix='v05-extracted-',dir=OUT) as directory:
            folder=Path(directory); archive.extractall(folder)
            count=verify_manifest(folder)
            source=verify_source_bundle_patch(folder,state)
            commands=verify_receipts(folder)
            matrix=read(folder/'TEST_MATRIX.json')
            assert len(matrix['cases'])==32 and all(row['status']=='passed' for row in matrix['cases'])
            assert matrix['gates']['G4']=='passed' and matrix['disposition']=='GO'
            if require_preflight:
                assert read(folder/'LOGS/archive-extraction-preflight.json')['status']=='passed'
            for row in matrix['cases']:
                for evidence in row['evidence']: assert (folder/evidence).is_file(), evidence
            return {'status':'passed','archive_sha256':sha(path),'archive_bytes':path.stat().st_size,
                    'crc':'passed','outer_manifest_entries':count,'source_bundle_patch':source,
                    'command_receipts':len(commands),'retained_failed_commands':sum(r['exit_status']!=0 for r in commands),
                    'executed_cases':32,'gates':['G0','G1','G2','G3','G4']}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--date',default=datetime.date.today().isoformat())
    args=ap.parse_args(); datetime.date.fromisoformat(args.date)
    destination=ROOT/('Swift-JSON-Vapor-V0_5-Return-'+args.date+'.zip')
    assert not destination.exists(), 'Do not overwrite an existing return'
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    assert not git('status','--porcelain'), 'Commit the source before freezing'
    baseline=read(DOSSIER/'BASELINE.json')
    branch=git('branch','--show-current').strip()
    assert branch==baseline['branch'] and branch!='main'
    assert git('rev-parse','main').strip()==baseline['preserved_main']
    assert git('rev-parse','origin/main').strip()==baseline['preserved_main']
    assert git('rev-parse',baseline['v0_commit']+'^{tree}').strip()==baseline['v0_tree']
    git('merge-base','--is-ancestor',baseline['v0_commit'],'HEAD')
    assert not git('diff',baseline['v0_commit'],'HEAD','--','Package.swift','Tools/Benchmarks')
    native=read(OUT/'native-evidence-audit.json'); assert native['status']=='passed'
    stage=Path(tempfile.mkdtemp(prefix='return-stage-',dir=OUT))
    logs=stage/'LOGS'; logs.mkdir()
    for name in ['API_DIFF.md','ERROR_POLICY.md','PLATFORM_MATRIX.md']:
        shutil.copy2(DOSSIER/name,stage/name)
    text=(DOSSIER/'RETURN.md').read_text()
    text=text.replace('**Native disposition: GO. Release approval: no.** G0–G3 are executed and passed on macOS 27 ARM64. Final return GO additionally requires the packager\'s actual fresh source/bundle/patch/archive checks; their result and final G4 ledger are in the ZIP\'s outer `RETURN.md`, `TEST_MATRIX.json` and `LOGS/archive-stage-verification.json`. This source dossier does not count the packaging plan as a pass.',
        '**Disposition: GO for V0.5 native engineering. Release approval: no.** G0–G4 passed. Fresh staged source/bundle/patch and extracted-archive checks passed before this final archive was installed. See `TEST_MATRIX.json`, `LOGS/archive-stage-verification.json` and `LOGS/archive-extraction-preflight.json`. The source ledger preserves its pre-packaging state; this outer ledger records the completed return.')
    (stage/'RETURN.md').write_text(text)
    checkout=stage/'SRC/Swift-JSON-Vapor'
    for relative in filter(None,git('ls-files','-z').split('\0')):
        source=ROOT/relative
        assert source.is_file() and not source.is_symlink(),relative
        assert not any(p in {'.git','.build','.qualification','.swiftpm'} for p in Path(relative).parts)
        target=checkout/relative; target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
    source_hashes=hashes(checkout); write(stage/'SRC/source-sha256.json',source_hashes)
    initial=read(ROOT/'Documentation/Qualification/BASELINE_FREEZE.json')['base_sha']
    for base,name in [(initial,'source.patch'),(baseline['v0_commit'],'v0_5.patch')]:
        (stage/'SRC'/name).write_bytes(subprocess.check_output(['git','diff','--binary',base,'HEAD'],cwd=ROOT))
    bundle=stage/'SRC/qualification.bundle';git('bundle','create',str(bundle),'--all')
    for file in sorted(OUT.iterdir()):
        if file.is_file() and file.suffix in {'.json','.log','.txt','.md','.jsonl'}:
            shutil.copy2(file,logs/file.name)
    if (OUT/'UPSTREAM').is_dir(): shutil.copytree(OUT/'UPSTREAM',logs/'UPSTREAM')
    external=Path(read(OUT/'external-consumer.json')['package_path'])
    for relative in ['Package.swift','Package.resolved','Sources/PublicConsumer/Consumer.swift']:
        target=stage/'SRC/NativePublicConsumer'/relative;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(external/relative,target)
    refs={line.split(' ',1)[1]:line.split(' ',1)[0] for line in git('show-ref').splitlines()}
    state={'date':args.date,'branch':branch,'initial_import_sha':initial,'v0_sha':baseline['v0_commit'],
           'v0_tree':baseline['v0_tree'],'final_sha':git('rev-parse','HEAD').strip(),
           'final_tree':git('rev-parse','HEAD^{tree}').strip(),'main_sha':refs['refs/heads/main'],
           'origin_main_sha':refs['refs/remotes/origin/main'],'preserved_refs':refs,
           'git_status_porcelain':'','root_lock':{'status':'genuine-generated-and-checkout-verified',
               'sha256':sha(ROOT/'Package.resolved'),'pins':read(ROOT/'Package.resolved')['pins']},
           'locks':{name:digest for name,digest in source_hashes.items() if name.endswith('Package.resolved')},
           'external_consumer_lock_sha256':sha(external/'Package.resolved'),
           'native_source_evidence':'LOGS/native-evidence-audit.json',
           'final_source_hashes':'SRC/source-sha256.json','agent_remote_writes':[],
           'upstream_modifications':[],'pin_or_deployment_changes':False,'production_release_approved':False}
    write(stage/'REPO_STATE.json',state)
    for args_,name in [(['show-ref'],'git-ref-state.log'),(['status','--short','--branch'],'git-status.log'),
                       (['log','--all','--decorate','--format=fuller'],'git-log.log'),
                       (['reflog','--all','--date=iso'],'git-reflog.log'),
                       (['diff','--stat',baseline['v0_commit'],'HEAD'],'git-diff-stat.log')]:
        (logs/name).write_text(git(*args_))
    packet=Path('/Users/thorfuchs/Downloads/Swift-JSON-Vapor-V0-Review-and-V0_5-Codex-Packet-2026-10-18.zip')
    assert sha(packet)==baseline['packet_sha256']
    inputs=stage/'INPUTS';inputs.mkdir();shutil.copy2(packet,inputs/packet.name)
    write(inputs/'PROVENANCE.json',{'packet_sha256':sha(packet),'authority':'User-authorized V0.5 brief; supplied sibling/V0 receipts remain historical; only LOGS contains our fresh executions'})
    benchmark=stage/'BENCHMARK';benchmark.mkdir()
    shutil.copy2(ROOT/'Tools/Benchmarks/Fixtures/UPSTREAM.json',benchmark/'UPSTREAM.json')
    write(benchmark/'STATUS.json',{'status':'not-run','reason':'Deferred to a later wave by the V0.5 request',
        'fixture_acquisition':'not-run','Foundation':'not-run','Swift-JSON':'not-run','YYJSON':'not-run',
        'NewCodable':'not-run; independently pinned and compiled adapter required',
        'timing_receipts':0,'historical_vapor_3598_numbers_used_as_local':False})
    matrix=read(DOSSIER/'TEST_MATRIX.json');matrix.update(execution_status='executed-and-archive-verified',
        kind='Final return ledger',disposition='GO');matrix['gates']['G4']='passed'
    row=next(row for row in matrix['cases'] if row['id']=='V05-31');row['status']='passed'
    row['note']='Fresh source/bundle checkout and both patch-to-final-tree checks executed; extracted candidate receipt retained; final archive is re-extracted and verified before installing the requested filename.'
    row['evidence'].append('LOGS/archive-extraction-preflight.json')
    write(stage/'TEST_MATRIX.json',matrix)
    receipts=verify_receipts(stage)
    write(logs/'COMMAND_INDEX.json',{'scope':'Fresh V0.5 recorder commands; failures retained',
                                   'commands':receipts})
    result=verify_source_bundle_patch(stage,state)
    (logs/'bundle-verification.log').write_text(result['bundle_verification_stdout']+result['bundle_verification_stderr'])
    write(logs/'archive-stage-verification.json',result)
    write(logs/'packaging-command.json',{'argv':[sys.executable,*sys.argv],'cwd':str(ROOT),
        'started_utc':started,'script_sha256':sha(Path(__file__)),'python_version':sys.version,
        'git_version':git('--version').strip(),'native_command_receipts':len(receipts),
        'final_source_commit':state['final_sha'],'profile':'SRC/Swift-JSON-Vapor/Documentation/Qualification/V0_5/TOOLCHAIN_PROFILE.json',
        'procedure':'Native evidence audited; source/bundle/patch verified; candidate ZIP extracted and verified; receipt added; final ZIP independently extracted and verified; only then rename to requested filename'})
    # Candidate extraction receipt is genuine evidence without self-hash recursion.
    placeholder=logs/'archive-extraction-preflight.json'
    write(placeholder,{'status':'pending','purpose':'replaced after candidate extraction'})
    manifest(stage)
    candidate=OUT/'return-candidate.zip';zip_stage(stage,candidate)
    preflight=verify_archive(candidate,state)
    preflight['scope']='Candidate archive before adding this completed receipt; final archive is independently verified again'
    write(placeholder,preflight);manifest(stage)
    final_temp=OUT/'return-final.zip';zip_stage(stage,final_temp)
    final=verify_archive(final_temp,state,require_preflight=True)
    assert not git('status','--porcelain')
    assert git('rev-parse','main').strip()==baseline['preserved_main']
    assert git('rev-parse','origin/main').strip()==baseline['preserved_main']
    os.replace(final_temp,destination)
    final.update(archive=str(destination),final_sha=state['final_sha'],
        ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),disposition='GO',
        final_zip_own_hash_is_external=True,stage=str(stage))
    write(OUT/'archive-verification.json',final)
    print(json.dumps(final,indent=2))

if __name__=='__main__': main()
