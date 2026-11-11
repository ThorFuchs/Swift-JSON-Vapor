#!/usr/bin/env python3
"""Portable bounded recorder: explicit native tool roles and isolated lane outputs.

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
import platform
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).absolute().parents[1]
EVIDENCE = ROOT / '.qualification/V1'
ARTIFACTS = EVIDENCE / 'lanes'
EXCLUDED = {'.git', '.build', '.swiftpm', '.qualification', '__pycache__'}
APPLE_ENV = {'DEVELOPER_DIR','SDKROOT','SWIFT_EXEC','SWIFTPM_CUSTOM_LIBS_DIR','TOOLCHAINS',
             'MACOSX_DEPLOYMENT_TARGET','IPHONEOS_DEPLOYMENT_TARGET','TVOS_DEPLOYMENT_TARGET',
             'WATCHOS_DEPLOYMENT_TARGET','DYLD_LIBRARY_PATH','DYLD_FRAMEWORK_PATH','DYLD_INSERT_LIBRARIES',
             'DYLD_PRINT_LIBRARIES','DYLD_FALLBACK_LIBRARY_PATH','DYLD_FALLBACK_FRAMEWORK_PATH'}
RUNTIME_ENV = {'ASAN_OPTIONS','LSAN_OPTIONS','TSAN_OPTIONS','UBSAN_OPTIONS','DYLD_PRINT_LIBRARIES','LD_DEBUG'}


def architecture(name):
    return {'arm64':'aarch64','aarch64':'aarch64','amd64':'x86_64','x86_64':'x86_64'}.get(name.lower(),name.lower())


def validate_profile(profile, system=None, machine=None, check_files=True):
    kind = profile.get('platform','macos')  # Retain the accepted V0.5 profile verbatim.
    if kind not in {'macos','linux'}: raise ValueError('Unknown profile platform')
    expected = 'Darwin' if kind == 'macos' else 'Linux'
    if (system or platform.system()) != expected: raise ValueError('Profile does not match the actual host OS')
    if profile.get('architecture') and architecture(profile['architecture']) != architecture(machine or platform.machine()):
        raise ValueError('Profile does not match the actual host architecture')
    roles = ['package_manager','compiler']
    if kind == 'macos': roles += ['developer_dir','sdk','pm_libraries']
    elif any(key in profile for key in ['developer_dir','sdk','pm_libraries']):
        raise ValueError('Linux profile must not contain Apple role placeholders')
    for key in roles:
        path = Path(profile.get(key,''))
        if not path.is_absolute() or (check_files and not path.exists()):
            raise ValueError('Missing absolute role: '+key)
        if check_files and key in ['package_manager','compiler'] and not os.access(path,os.X_OK):
            raise ValueError('Role is not executable: '+key)
    return kind


def selected_environment(profile, inherited):
    env = dict(inherited)
    if profile.get('platform','macos') == 'macos':
        selected = {'DEVELOPER_DIR':profile['developer_dir'],'SDKROOT':profile['sdk'],
                    'SWIFT_EXEC':profile['compiler'],'SWIFTPM_CUSTOM_LIBS_DIR':profile['pm_libraries']}
        removed = []
    else:
        removed = sorted(key for key in env if key in APPLE_ENV or key.startswith('DYLD_'))
        for key in removed: env.pop(key,None)
        # An explicit native compiler is legitimate. No ambient Apple PATH survives.
        paths = [str(Path(profile[key]).parent) for key in ['package_manager','compiler']]
        paths += ['/usr/local/sbin','/usr/local/bin','/usr/sbin','/usr/bin','/sbin','/bin']
        selected = {'SWIFT_EXEC':profile['compiler'],'PATH':':'.join(dict.fromkeys(paths))}
    env.update(selected)
    return env, selected, removed


def lane_context(profile, command, package, instrumentation='auto', configuration=None):
    is_pm = len(command)>1 and command[0] in ['swift',profile['package_manager']] and command[1] in ['package','build','test','run']
    sanitizers=[]
    for i,arg in enumerate(command if is_pm else []):
        if arg=='--sanitize' and i+1<len(command): sanitizers.append(command[i+1])
        elif arg.startswith('--sanitize='): sanitizers.append(arg.split('=',1)[1])
    if len(set(sanitizers))>1: raise ValueError('Do not combine instrumentation lanes')
    actual = sanitizers[0] if sanitizers else 'none'
    if instrumentation=='auto': instrumentation=actual
    if sanitizers and actual!=instrumentation: raise ValueError('Instrumentation flag and lane disagree')
    native_compile = is_pm and command[1] in ['build','test','run']
    if native_compile and instrumentation in {'address','thread'} and actual!=instrumentation:
        raise ValueError('Instrumented native commands must supply --sanitize explicitly')
    configs=[command[i+1] for i,arg in enumerate(command[:-1]) if arg in ['-c','--configuration']] if is_pm else []
    configs += [arg.split('=',1)[1] for arg in command if arg.startswith('--configuration=')] if is_pm else []
    if len(set(configs))>1: raise ValueError('Conflicting configurations')
    if configuration and configs and configuration!=configs[0]: raise ValueError('Configuration flag and lane disagree')
    return {'platform':profile.get('platform','macos'),'architecture':architecture(platform.machine()),
            'package':str(package),'instrumentation':instrumentation,
            'configuration':configuration or (configs[0] if configs else 'debug'),
            'profile':profile}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_hashes(root=None):
    root = root or ROOT
    result = {}
    for directory, names, files in os.walk(root):
        names[:] = sorted(n for n in names if n not in EXCLUDED
                          and Path(directory,n).absolute() not in {EVIDENCE,ARTIFACTS})
        for name in sorted(files):
            p = Path(directory) / name
            relative = p.relative_to(root).as_posix()
            if name.endswith('.zip') or (relative.startswith('Tools/Benchmarks/Fixtures/') and name in {
                'twitter.json', 'citm_catalog.json', 'canada.json', 'VERIFIED.json'}):
                continue
            if p.is_file() and not p.is_symlink(): result[relative] = sha(p)
    return dict(sorted(result.items()))


def capture(command, env=None, cwd=None):
    try:
        p = subprocess.run(command, cwd=cwd or ROOT, env=env, capture_output=True, text=True, timeout=25)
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
    # Packages outside the root, or inside a directory excluded from the root
    # walk, need their own namespace in the source map.
    if (not package.is_relative_to(ROOT) or package.is_relative_to(EVIDENCE)
        or package.is_relative_to(ARTIFACTS)
        or any(part in EXCLUDED for part in package.relative_to(ROOT).parts)):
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
    global ROOT, EVIDENCE, ARTIFACTS
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--label', required=True)
    ap.add_argument('--lane', default='root')
    ap.add_argument('--source-root',type=Path,default=ROOT)
    ap.add_argument('--wave',default='V1')
    ap.add_argument('--evidence-dir',type=Path)
    ap.add_argument('--artifacts-dir',type=Path)
    ap.add_argument('--package', type=Path)
    ap.add_argument('--cwd', type=Path)
    ap.add_argument('--profile', type=Path, default=ROOT / 'Documentation/Qualification/V1/Profiles/macos.json')
    ap.add_argument('--host-evidence',type=Path)
    ap.add_argument('--instrumentation',choices=['auto','none','address','thread','diagnostics'],default='auto')
    ap.add_argument('--configuration',choices=['debug','release'])
    ap.add_argument('--environment',action='append',default=[],metavar='KEY=VALUE')
    ap.add_argument('--min-free-bytes',type=int,default=0)
    ap.add_argument('--disk-floor-bytes',type=int,default=0)
    ap.add_argument('--disk-check-seconds',type=float,default=5)
    ap.add_argument('--timeout', type=int, default=480)
    ap.add_argument('--verbose', action='store_true')
    ap.add_argument('command', nargs=argparse.REMAINDER)
    args = ap.parse_args()
    if args.disk_check_seconds<=0 or args.disk_floor_bytes<0: ap.error('Invalid capacity monitor settings')
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not command or any('/' in s or s in {'', '.', '..'} for s in [args.label, args.lane,args.wave]):
        ap.error('Supply a command and safe label/lane')
    ROOT=args.source_root.absolute(); EVIDENCE=(args.evidence_dir or ROOT/'.qualification'/args.wave).absolute()
    ARTIFACTS=(args.artifacts_dir or EVIDENCE/'lanes').absolute()
    args.package=(args.package or ROOT).absolute();args.cwd=(args.cwd or ROOT).absolute()
    try:
        profile=json.loads(args.profile.read_text());kind=validate_profile(profile)
        env,selected,removed=selected_environment(profile,os.environ)
        context=lane_context(profile,command,args.package,args.instrumentation,args.configuration)
    except (OSError,ValueError,KeyError) as error: ap.error(str(error))
    if not (ROOT/'Package.swift').is_file() or not (args.package/'Package.swift').is_file():
        ap.error('Source and package roots must contain actual manifests')
    if EVIDENCE==ROOT or ARTIFACTS==ROOT or EVIDENCE==args.package or ARTIFACTS==args.package:
        ap.error('Evidence and artifact directories must not replace a source/package root')
    for item in args.environment:
        key,sep,value=item.partition('=')
        if not sep or key not in RUNTIME_ENV: ap.error('Unsupported recorded environment key')
        if kind=='linux' and key.startswith('DYLD_'): ap.error('Darwin loader environment is not a Linux runtime option')
        env[key]=value
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    receipt = EVIDENCE / (args.label + '.json')
    if receipt.exists(): ap.error('Receipt exists; select a fresh label')
    with (EVIDENCE / 'wave.lock').open('a') as lock:
        try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: ap.error('Another command from this wave is running')
        if shutil.disk_usage(ROOT).free < args.min_free_bytes: ap.error('Recorded capacity reserve unavailable')
        lane = ARTIFACTS / args.lane;lane.mkdir(parents=True,exist_ok=True)
        context_file=lane/'LANE.json'
        if context_file.exists() and json.loads(context_file.read_text())!=context:
            ap.error('Lane identity changed: use separate package/platform/configuration/instrumentation outputs')
        context_file.write_text(json.dumps(context,indent=2)+'\n')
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
                if any(arg==opt or arg.startswith(opt+'=') for arg in command):
                    ap.error('Recorder owns isolation flags; use --package and --lane')
            options = ['--package-path',str(args.package.absolute()),'--scratch-path',str(paths['scratch']),
                       '--cache-path',str(paths['cache']),'--config-path',str(paths['configuration']),
                       '--security-path',str(paths['security']),'--manifest-cache','local']
            if args.verbose: options.append('--very-verbose')
            command = command[:2]+options+command[2:]
        identities = {key:file_identity(profile[key]) for key in ['package_manager','compiler']}
        pm_child = Path(profile['package_manager']).parent/'swift-package'
        identities['package_manager_child'] = file_identity(pm_child) if pm_child.is_file() else {'unavailable':'No sibling swift-package executable; actual PM command outcome retained'}
        libraries = {str(p):sha(p) for directory in ['ManifestAPI','PluginAPI']
                     for p in sorted((Path(profile['pm_libraries'])/directory).rglob('*')) if p.is_file()} if kind=='macos' else {}
        probes=[[profile['package_manager'],'--version'],[profile['package_manager'],'package','--version'],[profile['compiler'],'--version']]
        probes += [['xcodebuild','-version'],['xcrun','--show-sdk-path'],['xcrun','--show-sdk-version']] if kind=='macos' else [['uname','-a'],['ldd','--version'],['cat','/etc/os-release']]
        tool = {'profile':profile,'profile_sha256':sha(args.profile),'binaries':identities,'libraries':libraries,
                'host':{'system':platform.system(),'release':platform.release(),'machine':platform.machine(),
                        'native_architecture_claim':'Requires independent host/container provenance; uname alone is insufficient'},
                'host_evidence':{'path':str(args.host_evidence),'sha256':sha(args.host_evidence),'contents':json.loads(args.host_evidence.read_text())} if args.host_evidence else None,
                'versions':[capture(probe,env) for probe in probes]}
        encoded = json.dumps(tool,sort_keys=True).encode()
        tool_name = 'toolchain-'+hashlib.sha256(encoded).hexdigest()+'.json'
        (EVIDENCE/tool_name).write_bytes(encoded+b'\n')
        record = {'requested_argv':original,'argv':command,'cwd':str(args.cwd.absolute()),'package_path':str(args.package.absolute()),
                  'wave':args.wave,'source_root':str(ROOT),'evidence_dir':str(EVIDENCE),'lane_context':context,
                  'toolchain':tool_name,'environment':{k:env.get(k) for k in sorted(set(selected)|APPLE_ENV|RUNTIME_ENV|{'PATH','CLANG_MODULE_CACHE_PATH','SWIFTPM_MODULECACHE_OVERRIDE','PYTHONPYCACHEPREFIX'})},
                  'removed_inherited_apple_keys':removed,
                  'lane_paths':{k:str(v) for k,v in paths.items()},'lane_paths_existed_before':prior_paths,
                  'cache_seeding':'none by recorder; see explicit cache-provenance receipts if present',
                  'source_before':save_sources(args.package.absolute()),'locks_before':locks(args.package.absolute()),
                  'git_before':capture(['git','status','--short','--branch']),
                  'disk_before':shutil.disk_usage(ROOT)._asdict(),
                  'observed_processes_before':swift_processes(),
                  'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'timeout_seconds':args.timeout,
                  'wave_serialization':'exclusive flock; no whole-host exclusivity claim'}
        started = time.monotonic(); timed_out=False; capacity_exhausted=False; capacity_samples=[]; signals=[]; code=127
        output = EVIDENCE/(args.label+'.log')
        with output.open('wb') as log:
            try:
                process=subprocess.Popen(command,cwd=args.cwd,env=env,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
                record['pid']=process.pid
                while True:
                    remaining=args.timeout-(time.monotonic()-started)
                    try:
                        code=process.wait(timeout=max(0.01,min(args.disk_check_seconds,remaining)))
                        break
                    except subprocess.TimeoutExpired:
                        free=shutil.disk_usage(ROOT).free
                        if args.disk_floor_bytes:
                            capacity_samples.append({'elapsed_seconds':round(time.monotonic()-started,3),'free_bytes':free})
                        capacity_exhausted=bool(args.disk_floor_bytes and free<args.disk_floor_bytes)
                        timed_out=time.monotonic()-started>=args.timeout
                        if capacity_exhausted or timed_out:break
                if capacity_exhausted or timed_out:
                    diagnostic=['sample',str(process.pid),'3','-file',str(EVIDENCE/(args.label+'.sample.txt'))] if kind=='macos' else ['ps','-p',str(process.pid),'-o','pid,ppid,etime,pcpu,comm']
                    if timed_out:record['timeout_sample']=capture(diagnostic,env)
                    os.killpg(process.pid,signal.SIGTERM); signals.append('SIGTERM to owned process group')
                    try: process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid,signal.SIGKILL); signals.append('SIGKILL to owned process group'); process.wait()
                    code=125 if capacity_exhausted else 124
            except OSError as error: log.write((str(error)+'\n').encode())
        record.update(exit_status=code,timed_out=timed_out,capacity_exhausted=capacity_exhausted,
                      disk_floor_bytes=args.disk_floor_bytes,capacity_samples=capacity_samples,termination_signals=signals,
                      ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),elapsed_seconds=round(time.monotonic()-started,3),
                      output=output.name,output_sha256=sha(output),source_after=save_sources(args.package.absolute()),locks_after=locks(args.package.absolute()),
                      disk_after=shutil.disk_usage(ROOT)._asdict(),git_after=capture(['git','status','--short','--branch']),
                      observed_processes_after=swift_processes())
        receipt.write_text(json.dumps(record,indent=2)+'\n')
        print(json.dumps({k:record[k] for k in ['argv','started_utc','ended_utc','elapsed_seconds','exit_status','timed_out','toolchain','source_before','source_after','output']},indent=2))
        print(output.read_text(errors='replace')[-2400:])
        return code

if __name__=='__main__': sys.exit(main())
