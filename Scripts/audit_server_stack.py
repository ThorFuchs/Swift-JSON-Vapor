#!/usr/bin/env python3
"""Read-only, commit-bound server-stack manifest/lock inventory; no compatibility pass."""
import argparse
import datetime
import hashlib
import itertools
import json
from pathlib import Path
import re
import subprocess


def git(path, *args):
    return subprocess.check_output(['git', '-C', str(path), *args], stderr=subprocess.PIPE)


def inventory(path):
    path = path.resolve()
    head = git(path, 'rev-parse', 'HEAD').decode().strip()
    manifest = git(path, 'show', head + ':Package.swift')
    requirements = []
    for match in re.finditer(r'\.package\(url:\s*"([^"]+)"\s*,\s*(exact|revision|from):\s*"([^"]+)"\s*\)', manifest.decode()):
        url, kind, value = match.groups()
        requirements.append({'url': url, 'kind': kind, 'value': value})
    try:
        lock = git(path, 'show', head + ':Package.resolved')
    except subprocess.CalledProcessError:
        lock = None
    pins = {pin['identity']: {'location': pin.get('location'), 'state': pin['state']}
            for pin in json.loads(lock)['pins']} if lock else {}
    return {'path': str(path), 'commit': head,
            'tree': git(path, 'rev-parse', head + '^{tree}').decode().strip(),
            'branch': git(path, 'branch', '--show-current').decode().strip(),
            'working_tree_status': git(path, 'status', '--porcelain=v1').decode(),
            'manifest_sha256': hashlib.sha256(manifest).hexdigest(),
            'working_manifest_matches_commit': (path / 'Package.swift').read_bytes() == manifest,
            'manifest_requirements': requirements,
            'lock_sha256': hashlib.sha256(lock).hexdigest() if lock else None,
            'lock_pin_count': len(pins), 'pins': pins,
            'working_lock_matches_commit': ((path / 'Package.resolved').read_bytes() == lock) if lock else None}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository', action='append', required=True, help='NAME=/absolute/checkout')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists(): parser.error('Use a fresh output file')
    repositories = {}
    for item in args.repository:
        name, separator, path = item.partition('=')
        if not separator or not name or name in repositories or not Path(path).is_absolute():
            parser.error('Unique NAME=/absolute/checkout required')
        repositories[name] = inventory(Path(path))
    comparisons = []
    for (a, left), (b, right) in itertools.combinations(repositories.items(), 2):
        shared = sorted(left['pins'].keys() & right['pins'].keys())
        comparisons.append({'repositories': [a, b], 'shared_lock_identities': len(shared),
            'same_selected_revision': [identity for identity in shared
                if left['pins'][identity]['state']['revision'] == right['pins'][identity]['state']['revision']],
            'different_selected_revision': [{'identity': identity, 'left': left['pins'][identity], 'right': right['pins'][identity]}
                for identity in shared if left['pins'][identity]['state']['revision'] != right['pins'][identity]['state']['revision']]})
    report = {'date': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'scope': 'Read-only committed manifest/lock identity comparison; dirty state recorded separately. Lock differences are not alone proof of incompatible constraints. No resolver/build/runtime qualification.',
              'repositories': repositories, 'comparisons': comparisons}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'scope': report['scope'], 'output': str(args.output),
        'commits': {name: value['commit'] for name, value in repositories.items()},
        'different_shared_revisions': [{'repositories': value['repositories'], 'identities': [row['identity'] for row in value['different_selected_revision']]} for value in comparisons]}, indent=2))


if __name__ == '__main__': main()
