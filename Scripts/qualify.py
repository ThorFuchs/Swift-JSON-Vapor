#!/usr/bin/env python3
"""Run one bounded qualification command and retain its source identity and output.

No SwiftPM commands are launched concurrently by this script. Invoke serially.
Evidence is deliberately outside the source tree identity to avoid self-reference.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / '.qualification' / '2026-10-18'
EXCLUDED = {'.git', '.build', '.swiftpm', '.qualification', '__pycache__'}


def source_hashes(root: Path = ROOT) -> dict[str, str]:
    paths = []
    for directory, names, files in os.walk(root):
        names[:] = sorted(n for n in names if n not in EXCLUDED)
        for name in sorted(files):
            path = Path(directory) / name
            relative = path.relative_to(root).as_posix()
            if name.endswith('.zip') or relative.startswith('Tools/Benchmarks/Fixtures/') and name in {
                'twitter.json', 'citm_catalog.json', 'canada.json', 'VERIFIED.json'
            }:
                continue
            if path.is_file() and not path.is_symlink():
                paths.append((relative, hashlib.sha256(path.read_bytes()).hexdigest()))
    return dict(sorted(paths))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--label', required=True)
    parser.add_argument('--timeout', type=int, default=300)
    parser.add_argument('--cwd', type=Path, default=ROOT)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command
    if command and command[0] == '--':
        command = command[1:]
    if not command or '/' in args.label or args.timeout <= 0:
        parser.error('supply a safe label, positive timeout, and command after --')
    if (Path(command[0]).name == 'swift' and len(command) > 1
            and command[1] in {'package', 'build', 'test', 'run'}
            and '--version' not in command and '--cache-path' not in command):
        parser.error('SwiftPM commands must explicitly select the isolated --cache-path (including help probes)')
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    receipt = EVIDENCE / (args.label + '.json')
    if receipt.exists():
        parser.error('receipt already exists; use a fresh label to retain failed attempts')
    hashes = source_hashes()
    encoded = json.dumps(hashes, sort_keys=True, separators=(',', ':')).encode()
    identity = hashlib.sha256(encoded).hexdigest()
    (EVIDENCE / ('sources-' + identity + '.json')).write_bytes(encoded + b'\n')
    environment = os.environ.copy()
    if platform.system() == 'Darwin':
        developer = environment.get('DEVELOPER_DIR', '/Applications/Xcode-beta.app/Contents/Developer')
        environment['DEVELOPER_DIR'] = developer
        environment['SDKROOT'] = developer + '/Platforms/MacOSX.platform/Developer/SDKs/MacOSX.sdk'
        environment['PATH'] = developer + '/Toolchains/XcodeDefault.xctoolchain/usr/bin:' + environment['PATH']
    environment['CLANG_MODULE_CACHE_PATH'] = str(EVIDENCE / 'cache' / 'clang')
    environment['SWIFTPM_MODULECACHE_OVERRIDE'] = str(EVIDENCE / 'cache' / 'modules')
    environment['PYTHONPYCACHEPREFIX'] = str(EVIDENCE / 'cache' / 'python')
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    begin = time.monotonic()
    record = {
        'command': command, 'cwd': str(args.cwd.resolve()), 'started_utc': started,
        'timeout_seconds': args.timeout, 'source_identity_sha256': identity,
        'source_hashes': 'sources-' + identity + '.json',
        'environment': {k: environment.get(k) for k in [
            'DEVELOPER_DIR', 'SDKROOT', 'PATH', 'CLANG_MODULE_CACHE_PATH', 'SWIFTPM_MODULECACHE_OVERRIDE',
            'PYTHONPYCACHEPREFIX'
        ]},
        'lock_sha256': hashlib.sha256((ROOT / 'Package.resolved').read_bytes()).hexdigest()
            if (ROOT / 'Package.resolved').is_file() else None,
    }
    timed_out = False
    with (EVIDENCE / (args.label + '.log')).open('wb') as output:
        try:
            process = subprocess.Popen(command, cwd=args.cwd, env=environment,
                                       stdout=output, stderr=subprocess.STDOUT, start_new_session=True)
            try:
                code = process.wait(timeout=args.timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    process.wait()
                code = 124
        except OSError as error:
            output.write((str(error) + '\n').encode())
            code = 127
    record.update(exit_status=code, timed_out=timed_out,
                  duration_seconds=round(time.monotonic() - begin, 3), output=args.label + '.log')
    receipt.write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record, indent=2))
    print((EVIDENCE / (args.label + '.log')).read_text(errors='replace')[-16000:])
    return code


if __name__ == '__main__':
    sys.exit(main())
