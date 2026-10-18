#!/usr/bin/env python3
"""Bounded V0.5 recorder: explicit tool roles, isolated lanes and a wave lock.

Use --profile to choose tools. The literal command `swift` selects that profile's
absolute PM entry point; swiftc remains the driver path, never its resolved target.
No dependency lock or cache is seeded automatically. Receipts are immutable.
"""
from __future__ import annotations
import argparse
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).absolute().parents[1]
EVIDENCE = ROOT / '.qualification/V0_5'
EXCLUDED = {'.git', '.build', '.swiftpm', '.qualification', '__pycache__'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_hashes(root=ROOT):
    result = {}
    for directory, names, files in os.walk(root):
        names[:] = sorted(n for n in names if n not in EXCLUDED)
        for name in sorted(files):
            p = Path(directory) / name
            relative = p.relative_to(root).as_posix()
            if name.endswith('.zip') or (relative.startswith('Tools/Benchmarks/Fixtures/') and name in {
                'twitter.json', 'citm_catalog.json', 'canada.json', 'VERIFIED.json'}):
                continue
            if p.is_file() and not p.is_symlink(): result[relative] = sha(p)
    return dict(sorted(result.items()))


def capture(command, env=None, cwd=ROOT):
    try:
        p = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True, timeout=25)
        return {'argv': command, 'exit_status': p.returncode, 'stdout': p.stdout, 'stderr': p.stderr}
    except (OSError, subprocess.TimeoutExpired) as e:
        return {'argv': command, 'unavailable': str(e)}


def file_identity(path):
    p = Path(path)
    return {'invocation_path': str(p), 'symlink_target': os.readlink(p) if p.is_symlink() else None,
            'sha256': sha(p), 'bytes': p.stat().st_size}


def swift_processes():
    result = capture(['ps', '-axo', 'pid,ppid,etime,pcpu,comm'])
    if 'stdout' in result:
        result['stdout'] = '\n'.join(line for line in result['stdout'].splitlines()
            if any(name in line for name in ['swift-package', 'swift-build', 'swift-test', 'swiftc', 'swift-frontend']))
    return result


def save_sources(package=ROOT):
    hashes = source_hashes()
    if not package.is_relative_to(ROOT):
        hashes.update({'@package/' + key:value for key,value in source_hashes(package).items()})
    encoded = json.dumps(hashes, sort_keys=True, separators=(',', ':')).encode()
    identity = hashlib.sha256(encoded).hexdigest()
    name = 'sources-' + identity + '.json'
    (EVIDENCE / name).write_bytes(encoded + b'\n')
    return {'identity_sha256': identity, 'map': name}


def locks(package):
    paths = {ROOT / 'Package.resolved', package / 'Package.resolved'}
    return {str(p): {'exists': p.is_file(), 'sha256': sha(p) if p.is_file() else None,
                     'contents': json.loads(p.read_text()) if p.is_file() else None} for p in sorted(paths)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--label', required=True)
    ap.add_argument('--lane', default='root')
    ap.add_argument('--package', type=Path, default=ROOT)
    ap.add_argument('--cwd', type=Path, default=ROOT)
    ap.add_argument('--profile', type=Path, default=ROOT / 'Documentation/Qualification/V0_5/TOOLCHAIN_PROFILE.json')
    ap.add_argument('--timeout', type=int, default=480)
    ap.add_argument('--verbose', action='store_true')
    ap.add_argument('command', nargs=argparse.REMAINDER)
    args = ap.parse_args()
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not command or any('/' in s or s in {'', '.', '..'} for s in [args.label, args.lane]):
        ap.error('Supply a command and safe label/lane')
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    receipt = EVIDENCE / (args.label + '.json')
    if receipt.exists(): ap.error('Receipt exists; select a fresh label')
    with (EVIDENCE / 'wave.lock').open('a') as lock:
        try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: ap.error('Another command from this wave is running')
        profile = json.loads(args.profile.read_text())
        for key in ['package_manager', 'compiler', 'developer_dir', 'sdk', 'pm_libraries']:
            p = Path(profile[key])
            if not p.is_absolute() or not p.exists(): ap.error('Missing absolute role: ' + key)
        env = os.environ.copy()
        selected = {'DEVELOPER_DIR': profile['developer_dir'], 'SDKROOT': profile['sdk'],
                    'SWIFT_EXEC': profile['compiler'], 'SWIFTPM_CUSTOM_LIBS_DIR': profile['pm_libraries']}
        # An explicit profile is authoritative; never replace it by prepending Xcode to PATH.
        env.update(selected)
        lane = EVIDENCE / 'lanes' / args.lane
        paths = {name: lane / name for name in ['scratch','cache','configuration','security','modules','python']}
        prior_paths = {name: p.exists() for name,p in paths.items()}
        for p in paths.values(): p.mkdir(parents=True, exist_ok=True)
        env.update(CLANG_MODULE_CACHE_PATH=str(paths['modules']), SWIFTPM_MODULECACHE_OVERRIDE=str(paths['modules']),
                   PYTHONPYCACHEPREFIX=str(paths['python']))
        original = list(command)
        if command[0] == 'swift': command[0] = profile['package_manager']
        if command[0] == 'swiftc': command[0] = profile['compiler']
        is_pm = command[0] == profile['package_manager'] and len(command)>1 and command[1] in {'package','build','test','run'}
        if is_pm:
            for opt in ['--package-path','--scratch-path','--cache-path','--config-path','--security-path']:
                if opt in command: ap.error('Recorder owns isolation flags; use --package and --lane')
            options = ['--package-path',str(args.package.absolute()),'--scratch-path',str(paths['scratch']),
                       '--cache-path',str(paths['cache']),'--config-path',str(paths['configuration']),
                       '--security-path',str(paths['security']),'--manifest-cache','local']
            if args.verbose: options.append('--very-verbose')
            command = command[:2]+options+command[2:]
        identities = {key:file_identity(profile[key]) for key in ['package_manager','compiler']}
        pm_child = Path(profile['package_manager']).parent/'swift-package'
        identities['package_manager_child'] = file_identity(pm_child)
        libraries = {str(p):sha(p) for directory in ['ManifestAPI','PluginAPI']
                     for p in sorted((Path(profile['pm_libraries'])/directory).rglob('*')) if p.is_file()}
        tool = {'profile':profile,'profile_sha256':sha(args.profile),'binaries':identities,'libraries':libraries,
                'versions':[capture([profile['package_manager'],'--version'],env),
                            capture([profile['package_manager'],'package','--version'],env),
                            capture([profile['compiler'],'--version'],env),capture(['xcodebuild','-version'],env),
                            capture(['xcrun','--show-sdk-path'],env),capture(['xcrun','--show-sdk-version'],env)]}
        encoded = json.dumps(tool,sort_keys=True).encode()
        tool_name = 'toolchain-'+hashlib.sha256(encoded).hexdigest()+'.json'
        (EVIDENCE/tool_name).write_bytes(encoded+b'\n')
        record = {'requested_argv':original,'argv':command,'cwd':str(args.cwd.absolute()),'package_path':str(args.package.absolute()),
                  'toolchain':tool_name,'environment':{k:env.get(k) for k in [*selected,'PATH','CLANG_MODULE_CACHE_PATH','SWIFTPM_MODULECACHE_OVERRIDE','PYTHONPYCACHEPREFIX']},
                  'lane_paths':{k:str(v) for k,v in paths.items()},'lane_paths_existed_before':prior_paths,
                  'cache_seeding':'none by recorder; see explicit cache-provenance receipts if present',
                  'source_before':save_sources(args.package.absolute()),'locks_before':locks(args.package.absolute()),
                  'git_before':capture(['git','status','--short','--branch']),
                  'disk_before':shutil.disk_usage(ROOT)._asdict(),
                  'observed_processes_before':swift_processes(),
                  'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'timeout_seconds':args.timeout,
                  'wave_serialization':'exclusive flock; no whole-host exclusivity claim'}
        started = time.monotonic(); timed_out=False; signals=[]; code=127
        output = EVIDENCE/(args.label+'.log')
        with output.open('wb') as log:
            try:
                process=subprocess.Popen(command,cwd=args.cwd,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
                record['pid']=process.pid
                try: code=process.wait(timeout=args.timeout)
                except subprocess.TimeoutExpired:
                    timed_out=True
                    sample=capture(['sample',str(process.pid),'3','-file',str(EVIDENCE/(args.label+'.sample.txt'))],env)
                    record['timeout_sample']=sample
                    os.killpg(process.pid,signal.SIGTERM); signals.append('SIGTERM to owned process group')
                    try: process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid,signal.SIGKILL); signals.append('SIGKILL to owned process group'); process.wait()
                    code=124
            except OSError as error: log.write((str(error)+'\n').encode())
        record.update(exit_status=code,timed_out=timed_out,termination_signals=signals,
                      ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_seconds=round(time.monotonic()-started,3),
                      output=output.name,output_sha256=sha(output),source_after=save_sources(args.package.absolute()),locks_after=locks(args.package.absolute()),
                      disk_after=shutil.disk_usage(ROOT)._asdict(),git_after=capture(['git','status','--short','--branch']),
                      observed_processes_after=swift_processes())
        receipt.write_text(json.dumps(record,indent=2)+'\n')
        print(json.dumps({k:record[k] for k in ['argv','started_utc','ended_utc','elapsed_seconds','exit_status','timed_out','toolchain','source_before','source_after','output']},indent=2))
        print(output.read_text(errors='replace')[-14000:])
        return code

if __name__=='__main__': sys.exit(main())
