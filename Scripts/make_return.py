#!/usr/bin/env python3
"""Assemble the local V0 return from a clean, committed topic branch.

Excludes builds, caches and downloaded datasets. The source checkout, patch and
Git bundle permit independent inspection without publishing anything.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DATE = '2026-10-18'
EVIDENCE = ROOT / '.qualification' / DATE
DOSSIER = ROOT / 'Documentation/Qualification' / ('Return-' + DATE)
STAGE = EVIDENCE / 'return-stage'
ARCHIVE = ROOT / ('Swift-JSON-Vapor-V0-Return-' + DATE + '.zip')


def git(*arguments: str) -> bytes:
    return subprocess.check_output(['git', *arguments], cwd=ROOT)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    status = git('status', '--porcelain').decode()
    if status:
        raise SystemExit('Commit the source and dossier before freezing: ' + status)
    if STAGE.exists():
        shutil.rmtree(STAGE)
    STAGE.mkdir(parents=True)
    for path in sorted(DOSSIER.iterdir()):
        if path.is_file():
            shutil.copy2(path, STAGE / path.name)
    checkout = STAGE / 'SRC/Swift-JSON-Vapor'
    source_hashes = {}
    paths = git('ls-files', '-z').decode().split('\0')
    for relative in filter(None, paths):
        source = ROOT / relative
        if source.is_symlink() or not source.is_file():
            raise SystemExit('Only regular source files are accepted: ' + relative)
        if any(part in {'.build', '.qualification', '.git'} for part in Path(relative).parts):
            raise SystemExit('Build/cache data must not be tracked: ' + relative)
        target = checkout / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        source_hashes[relative] = digest(source)
    (STAGE / 'SRC/source-sha256.json').write_text(json.dumps(source_hashes, indent=2) + '\n')
    base = json.loads((ROOT / 'Documentation/Qualification/BASELINE_FREEZE.json').read_text())['base_sha']
    branch = git('branch', '--show-current').decode().strip()
    external_state = json.loads((DOSSIER / 'EXTERNAL_GIT_STATE.json').read_text())
    expected_main = external_state['main_sha_to_preserve']
    if branch == 'main' or git('rev-parse', 'main').decode().strip() != expected_main:
        raise SystemExit('Preserve the recorded external main state and freeze on a topic branch')
    (STAGE / 'SRC/source.patch').write_bytes(git('diff', '--binary', base, 'HEAD'))
    bundle = STAGE / 'SRC/qualification.bundle'
    subprocess.run(['git', 'bundle', 'create', str(bundle), 'main', branch], cwd=ROOT, check=True)
    bundle_check = subprocess.run(['git', 'bundle', 'verify', str(bundle)], cwd=ROOT,
                                  capture_output=True, text=True, check=True)
    logs = STAGE / 'LOGS'
    logs.mkdir(exist_ok=True)
    for path in sorted(EVIDENCE.iterdir()):
        if path.is_file() and path.suffix in {'.json', '.log', '.txt', '.md'}:
            shutil.copy2(path, logs / path.name)
    shutil.copytree(EVIDENCE / 'UPSTREAM', logs / 'UPSTREAM')
    shutil.copy2(EVIDENCE / 'candidate-baseline.tar', STAGE / 'SRC/candidate-baseline.tar')
    (logs / 'bundle-verification.log').write_text(bundle_check.stdout + bundle_check.stderr)
    (logs / 'git-status.log').write_bytes(git('status', '--short', '--branch'))
    (logs / 'git-log.log').write_bytes(git('log', '--format=fuller', '--decorate', '--all'))
    (logs / 'git-reflog.log').write_bytes(git('reflog', '--all', '--date=iso'))
    (logs / 'git-diff-stat.log').write_bytes(git('diff', '--stat', base, 'HEAD'))
    staged_check = subprocess.run(['python3', 'Scripts/check_bootstrap.py'], cwd=checkout,
                                  capture_output=True, text=True)
    (logs / 'staged-source-static-check.log').write_text(staged_check.stdout + staged_check.stderr)
    if staged_check.returncode:
        raise SystemExit('Staged source failed static bootstrap check')
    lock = ROOT / 'Package.resolved'
    state = {
        'date': DATE, 'branch': branch, 'base_sha': base,
        'freeze_sha': git('rev-parse', '27d1b68^{commit}').decode().strip(),
        'final_sha': git('rev-parse', 'HEAD').decode().strip(),
        'final_tree': git('rev-parse', 'HEAD^{tree}').decode().strip(),
        'main_sha': git('rev-parse', 'main').decode().strip(),
        'initial_main_sha': base, 'external_git_state': external_state,
        'git_status_porcelain': status, 'ignored_build_and_evidence_data_present': True,
        'root_lockfile': {'status': 'present' if lock.is_file() else 'absent-unresolved-graph',
                          'sha256': digest(lock) if lock.is_file() else None},
        'available_lockfiles': {p: sha for p, sha in source_hashes.items() if p.endswith('Package.resolved')},
        'pins': json.loads((ROOT / 'Documentation/Qualification/BASELINE.json').read_text())['upstreams'],
        'tested_source_hashes': 'LOGS/sources-*.json (one identity per command receipt)',
        'final_source_hashes': 'SRC/source-sha256.json',
        'agent_remote_write_actions': [], 'release_approved': False,
    }
    (STAGE / 'REPO_STATE.json').write_text(json.dumps(state, indent=2) + '\n')
    benchmark = STAGE / 'BENCHMARK'
    benchmark.mkdir()
    shutil.copy2(ROOT / 'Tools/Benchmarks/Fixtures/UPSTREAM.json', benchmark / 'UPSTREAM.json')
    benchmark_status = {
        'fixture_preparation': 'not-run', 'reason': 'G0 stop rule: Vapor graph unresolved',
        'B1_DOM': 'not-run', 'B2_Codable': 'not-run', 'B3_NewCodable': 'not-run',
        'B4_schema': 'not-run', 'B5_HTTP_throughput': 'not-run',
        'timing_receipts': 0, 'historical_measurements_used_as_local': False,
        'fixture_byte_hashes': None, 'fixture_git_blob_identities': 'UPSTREAM.json',
    }
    (benchmark / 'STATUS.json').write_text(json.dumps(benchmark_status, indent=2) + '\n')
    entries = sorted(p for p in STAGE.rglob('*') if p.is_file())
    (STAGE / 'MANIFEST.sha256').write_text(''.join(
        digest(path) + '  ' + path.relative_to(STAGE).as_posix() + '\n' for path in entries))
    with zipfile.ZipFile(ARCHIVE, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(p for p in STAGE.rglob('*') if p.is_file()):
            archive.write(path, path.relative_to(STAGE).as_posix())
    extraction = EVIDENCE / 'extraction-audit'
    if extraction.exists():
        shutil.rmtree(extraction)
    with zipfile.ZipFile(ARCHIVE) as archive:
        if archive.testzip() is not None:
            raise SystemExit('ZIP CRC check failed')
        archive.extractall(extraction)
    count = 0
    for line in (extraction / 'MANIFEST.sha256').read_text().splitlines():
        expected, relative = line.split('  ', 1)
        if digest(extraction / relative) != expected:
            raise SystemExit('Archive digest mismatch: ' + relative)
        count += 1
    extracted_source = extraction / 'SRC/Swift-JSON-Vapor'
    for relative, expected in source_hashes.items():
        if digest(extracted_source / relative) != expected:
            raise SystemExit('Source digest mismatch: ' + relative)
    extracted_check = subprocess.run(['python3', 'Scripts/check_bootstrap.py'], cwd=extracted_source,
                                     capture_output=True, text=True, check=True)
    validation = {
        'archive': str(ARCHIVE), 'sha256': digest(ARCHIVE), 'bytes': ARCHIVE.stat().st_size,
        'manifest_files_verified': count, 'source_files_verified': len(source_hashes),
        'zip_crc': 'passed', 'bundle_verification': 'passed',
        'extracted_static_check': extracted_check.stdout,
        'extracted_native_build_or_tests': 'not-run',
    }
    (EVIDENCE / 'return-zip-validation.json').write_text(json.dumps(validation, indent=2) + '\n')
    print(json.dumps(validation, indent=2))


if __name__ == '__main__':
    main()
