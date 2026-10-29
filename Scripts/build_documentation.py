#!/usr/bin/env python3
"""Extract real public graphs and qualify DocC from a successful external consumer build/run."""
import argparse
import datetime
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
from urllib.parse import unquote, urlsplit
import documentation_examples
import qualify

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def coverage(graphs):
    symbols = {}
    for path in sorted(graphs.glob('*.symbols.json')):
        for symbol in json.loads(path.read_text())['symbols']:
            if symbol['kind']['identifier'] == 'swift.extension' or not symbol.get('location'):
                continue
            source = Path(unquote(urlsplit(symbol['location']['uri']).path)).resolve()
            if not source.is_relative_to(ROOT / 'Sources/JSONVapor'):
                continue
            if symbol['accessLevel'] != 'public':
                raise ValueError('Unexpected access level in public graph')
            symbols[symbol['identifier']['precise']] = dict(symbol, source=source.relative_to(ROOT).as_posix())
    if not symbols:
        raise ValueError('No authored public symbols extracted')
    owners = {symbol['source'] for symbol in symbols.values()}
    expected = {p.relative_to(ROOT).as_posix() for p in (ROOT / 'Sources/JSONVapor').glob('*.swift')}
    if owners != expected:
        raise ValueError('Public graph does not cover every shipping source: ' + str(expected - owners))
    titles = {s['names']['title'] for s in symbols.values()}
    for title in ['parseExactJSON(using:)', 'useJSONVapor(_:)']:
        if title not in titles:
            raise ValueError('Missing public extension member: ' + title)
    failures, rows = [], []
    for symbol in sorted(symbols.values(), key=lambda s: s['identifier']['precise']):
        text = '\n'.join(line['text'] for line in symbol.get('docComment', {}).get('lines', []))
        label = '.'.join(symbol['pathComponents'])
        errors = []
        if not text.strip() or text.lstrip().startswith('- '):
            errors.append('missing summary')
        signature = symbol.get('functionSignature', {})
        for parameter in signature.get('parameters', []):
            name = parameter.get('internalName', parameter['name'])
            if not re.search(r'^\s*- (?:Parameter )?' + re.escape(name) + r':\s*\S', text, re.M):
                errors.append('missing parameter ' + name)
        declaration = ''.join(f['spelling'] for f in symbol.get('declarationFragments', []))
        if re.search(r'\b(?:throws|rethrows)\b', declaration) and not re.search(r'^\s*- Throws:\s*\S', text, re.M):
            errors.append('missing throws contract')
        result = ''.join(f['spelling'] for f in signature.get('returns', []))
        if (symbol['kind']['identifier'] != 'swift.init' and result not in {'', '()', 'Void'}
                and not re.search(r'^\s*- Returns:\s*\S', text, re.M)):
            errors.append('missing return contract')
        rows.append({'symbol': label, 'identifier': symbol['identifier']['precise'],
                     'source': symbol['source'], 'errors': errors})
        failures.extend(label + ': ' + error for error in errors)
    return {'status': 'passed' if not failures else 'failed', 'authored_public_symbols': len(rows),
            'covered_source_files': sorted(owners), 'symbols': rows, 'errors': failures,
            'policy': 'Actual compiler graphs, source-owned public declarations including external-type extensions; extension containers and compiler-synthesized/no-location symbols excluded. Useful summaries plus named parameters, throws and non-Void returns checked.'}


def package_archive(archive, output, stem='JSONVapor-DocC', manifest_name='DocC.MANIFEST.sha256'):
    entries = []
    for path in sorted(archive.rglob('*')):
        if path.is_symlink():
            raise ValueError('Symlink in compiled archive')
        if path.is_file():
            entries.append((path.relative_to(archive.parent).as_posix(), path.read_bytes()))
    if not entries:
        raise ValueError('Empty compiled archive')
    manifest = output / manifest_name
    manifest.write_text(''.join(hashlib.sha256(data).hexdigest() + '  ' + name + '\n' for name, data in entries))
    packed = output / (stem + '.tar.gz')
    with packed.open('wb') as raw:
        with gzip.GzipFile(fileobj=raw, mode='wb', filename='', mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode='w', format=tarfile.GNU_FORMAT) as tar:
                for name, data in entries:
                    info = tarfile.TarInfo(name); info.size = len(data); info.mode = 0o644
                    tar.addfile(info, io.BytesIO(data))
    with tarfile.open(packed) as tar:
        members = tar.getmembers()
        if len(members) != len(entries):
            raise ValueError('DocC transport inventory differs')
        for member, (name, data) in zip(members, entries):
            if not member.isfile() or member.name != name or tar.extractfile(member).read() != data:
                raise ValueError('DocC transport bytes differ')
    return {'archive': str(packed), 'sha256': sha(packed), 'file_manifest': str(manifest),
            'file_manifest_sha256': sha(manifest), 'file_count': len(entries),
            'policy': 'Preserved native filenames inside verified deterministic tar/gzip transport; no uploader-driven renaming'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', type=Path, required=True)
    parser.add_argument('--discovery', type=Path, required=True)
    parser.add_argument('--consumer-receipt', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    if output.exists(): parser.error('Use a fresh output directory')
    output.mkdir(parents=True)
    report = {'status': 'failed', 'date': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'scope': 'Real native symbol extraction, authored public comment coverage and DocC; site/browser/deployment are separate', 'commands': []}
    try:
        profile = json.loads(args.profile.read_text()); kind = qualify.validate_profile(profile)
        env, _, _ = qualify.selected_environment(profile, os.environ)
        discovery = json.loads(args.discovery.read_text())
        build_path = Path(discovery['build_receipt']); build = json.loads(build_path.read_text())
        run = json.loads(args.consumer_receipt.read_text())
        for record, path in [(build, build_path), (run, args.consumer_receipt)]:
            if type(record['exit_status']) is not int or record['exit_status'] != 0 or record['timed_out'] or record['capacity_exhausted']:
                raise ValueError('Successful ordinary consumer build/run required')
            if sha(path.parent / record['output']) != record['output_sha256']:
                raise ValueError('Consumer command log hash differs')
        binary = Path(discovery['binary'])
        if discovery['status'] != 'passed' or sha(binary) != discovery['binary_sha256'] or sha(build_path) != discovery['build_receipt_sha256']:
            raise ValueError('Discovered executable/build identity differs')
        if run['argv'][0] != str(binary) or run['lane_context'] != build['lane_context']:
            raise ValueError('Consumer execution does not match discovered build')
        if build['lane_context']['profile'] != profile or build['lane_context']['instrumentation'] != 'none':
            raise ValueError('Ordinary approved profile required')
        source, inventory = documentation_examples.generate()
        package = Path(build['package_path'])
        if package.is_relative_to(ROOT): raise ValueError('Documentation consumer must be outside root')
        if (package / 'Sources/PublicConsumer/DocumentationExamples.swift').read_text() != source:
            raise ValueError('Executed consumer differs from current Markdown examples')
        log = (args.consumer_receipt.parent / run['output']).read_text()
        expected = [s['file'] + '#' + str(s['swift_ordinal']) for s in inventory['snippets'] if s['kind'].startswith('executable')]
        actual = [line.removeprefix('DOCUMENTATION EXAMPLE PASS: ') for line in log.splitlines() if line.startswith('DOCUMENTATION EXAMPLE PASS: ')]
        if actual != expected or 'PUBLIC DOCUMENTATION PASS:' not in log or 'PUBLIC CONSUMER PASS:' not in log:
            raise ValueError('Incomplete/duplicated/mixed public-example completion')
        compiled_keys = {'Package.swift', 'Package.resolved'} | {p.relative_to(ROOT).as_posix() for p in (ROOT / 'Sources/JSONVapor').rglob('*') if p.is_file()}
        for phase in ['source_before', 'source_after']:
            mapping = json.loads((build_path.parent / build[phase]['map']).read_text())
            for key in compiled_keys:
                if mapping[key] != sha(ROOT / key): raise ValueError('Compiled input changed: ' + key)
        tools = {name: Path(profile['compiler']).parent / name for name in ['swift-symbolgraph-extract', 'docc']}
        report.update(profile_sha256=sha(args.profile), tools={k: qualify.file_identity(v) for k, v in tools.items()},
                      consumer_discovery_sha256=sha(args.discovery), consumer_run_receipt_sha256=sha(args.consumer_receipt),
                      executed_examples=inventory, source_hashes={k: sha(ROOT / k) for k in sorted(compiled_keys)})
        graphs = output / 'symbols'; graphs.mkdir(); modules = output / 'modules'; modules.mkdir()
        def run_command(argv, name, timeout):
            result = subprocess.run([str(v) for v in argv], env=env, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
            path = output / (name + '.log'); path.write_text(result.stdout + result.stderr)
            record = {'argv': [str(v) for v in argv], 'exit_status': result.returncode,
                      'log': path.name, 'log_sha256': sha(path)}
            report['commands'].append(record)
            if result.returncode: raise ValueError(name + ' command failed; inspect retained log')
        argv = [tools['swift-symbolgraph-extract'], '-module-name', 'JSONVapor', '-I', binary.parent,
                '-minimum-access-level', 'public', '-skip-synthesized-members', '-skip-inherited-docs',
                '-emit-extension-block-symbols', '-output-dir', graphs, '-module-cache-path', modules]
        if kind == 'macos':
            arch = {'arm64': 'arm64', 'aarch64': 'arm64', 'x86_64': 'x86_64'}[profile['architecture']]
            argv += ['-sdk', profile['sdk'], '-target', arch + '-apple-macos27.0']
        maps = Path(build['lane_paths']['scratch']) / 'out/Intermediates.noindex/GeneratedModuleMaps'
        for path in sorted(maps.glob('*.modulemap')):
            if not (binary.parent / (path.stem + '.swiftmodule')).exists(): argv += ['-Xcc', '-fmodule-map-file=' + str(path)]
        for path in sorted((Path(build['lane_paths']['scratch']) / 'checkouts').glob('*/Sources/*/include')):
            argv += ['-Xcc', '-I' + str(path)]
        run_command(argv, 'symbol-extraction', 180)
        covered = coverage(graphs); (output / 'COVERAGE.json').write_text(json.dumps(covered, indent=2) + '\n')
        report['coverage'] = covered
        if covered['errors']: raise ValueError('Public comment coverage failed')
        archive = output / 'JSONVapor.doccarchive'; diagnostics = output / 'diagnostics.json'
        run_command([tools['docc'], 'convert', ROOT / 'Sources/JSONVapor/Documentation.docc',
                     '--additional-symbol-graph-dir', graphs, '--output-dir', archive,
                     '--fallback-bundle-identifier', 'org.swift-json-vapor.JSONVapor',
                     '--fallback-display-name', 'JSONVapor', '--warnings-as-errors',
                     '--no-transform-for-static-hosting', '--diagnostics-file', diagnostics], 'docc-convert', 180)
        report['diagnostics_sha256'] = sha(diagnostics)
        report['symbol_graphs'] = {p.name: sha(p) for p in graphs.glob('*.symbols.json')}
        report['catalog'] = package_archive(archive, output)
        report['archive_path'] = str(archive)
        report['status'] = 'passed'
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        report['error'] = str(error)
    (output / 'RESULT.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ['status', 'scope', 'error'] if k in report}, indent=2))
    return 0 if report['status'] == 'passed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
