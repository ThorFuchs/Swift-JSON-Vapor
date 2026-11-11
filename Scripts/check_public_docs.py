#!/usr/bin/env python3
"""Offline public source/navigation checks; never a native DocC/site pass."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
CATALOG = 'Sources/JSONVapor/Documentation.docc'
PUBLIC = [
    'README.md', 'CONTRIBUTING.md', 'INDEX.md', 'SUPPORT.md', 'SECURITY.md',
    'THIRD_PARTY_NOTICES.md', 'CHANGELOG.md', '.github/PULL_REQUEST_TEMPLATE.md',
    'Documentation/README.md', 'Documentation/GettingStarted.md',
    'Documentation/DocumentationTooling.md',
    'Documentation/Release/RC1/PUBLIC_READINESS.md',
    'Documentation/Release/RC1/PAGES_DEPLOYMENT.md',
    'Examples/VaporServer/README.md', 'Examples/PublicConsumer/README.md',
    *[CATALOG + '/' + name + '.md' for name in [
        'JSONVapor', 'ExactJSONAndHTTP', 'TypedContentAndContext',
        'OfflineSchemaAndFailures', 'ResourcesAndCancellation']],
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def markdown(text):
    """Separate fenced snippets from prose without treating code as links."""
    prose, snippets, body = [], [], []
    opening = None
    for number, line in enumerate(text.splitlines(keepends=True), 1):
        match = re.match(r'^\s*(`{3,}|~{3,})([^\n]*)\n?$', line)
        if opening is None:
            if match:
                opening = (match[1], match[2].strip(), number)
                body = []
            else:
                prose.append(line)
        elif (match and match[1][0] == opening[0][0]
              and len(match[1]) >= len(opening[0]) and not match[2].strip()):
            snippets.append({'language': opening[1], 'line': opening[2], 'source': ''.join(body)})
            opening = None
        else:
            body.append(line)
    if opening is not None:
        raise ValueError('Unclosed fenced block at line ' + str(opening[2]))
    return ''.join(prose), snippets


def local_target(source, target):
    parts = urlsplit(target)
    if parts.scheme or parts.netloc:
        return None
    path = (source.parent / unquote(parts.path)).resolve() if parts.path else source
    if not path.is_relative_to(ROOT):
        raise ValueError('Local link escapes repository: ' + target)
    parent = ROOT
    for name in path.relative_to(ROOT).parts:
        if name not in {entry.name for entry in parent.iterdir()}:
            raise ValueError('Missing or case-mismatched link: ' + target)
        parent = parent / name
    if not path.is_file():
        raise ValueError('Local link is not a file: ' + target)
    return path


def check():
    files, examples = {}, []
    local_links = external_links = article_links = 0
    for name in PUBLIC:
        path = ROOT / name
        text = path.read_text(encoding='utf-8')
        if '/Users/' in text or '/private/tmp/' in text:
            raise ValueError('Private machine path in public source: ' + name)
        prose, snippets = markdown(text)
        for target in re.findall(r'(?<!!)\[[^\]]+\]\(([^)\s]+)\)', prose):
            if local_target(path, target) is None:
                external_links += 1
            else:
                local_links += 1
        for article in re.findall(r'<doc:([^>]+)>', prose):
            local_target(path, article + '.md')
            article_links += 1
        for snippet in snippets:
            if snippet['language'] != 'swift':
                continue
            source = snippet['source']
            kind = 'manifest-fragment' if source.lstrip().startswith(('.package(', '.product(')) else 'executable-example'
            examples.append({'file': name, 'line': snippet['line'], 'kind': kind,
                             'sha256': sha(source.encode()), 'native_validation': 'not-run'})
        files[name] = sha(path.read_bytes())
    readme = (ROOT / 'README.md').read_text()
    pins = {p['identity']: p['state']['version'] for p in json.loads((ROOT / 'Package.resolved').read_text())['pins']}
    for identity in ['swift-json', 'vapor']:
        if pins[identity] not in readme:
            raise ValueError('README omits actual pin: ' + identity)
    if not any(label in readme for label in ('CONDITIONAL', 'HOLD')):
        raise ValueError('Current unapproved maturity label missing')
    return {'status': 'passed', 'scope': 'Offline allowlisted source/file-link/fence checks only; fragments not compiled, compiler symbols/anchors/external URLs not resolved',
            'date': datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'checker_sha256': sha(Path(__file__).read_bytes()), 'files': files,
            'local_file_links_checked': local_links, 'docc_article_links_checked': article_links,
            'external_links_not_fetched': external_links, 'swift_fences': examples,
            'native_docc': 'not-run', 'public_example_execution': 'not-run',
            'static_site_build': 'not-run', 'browser_acceptance': 'not-run', 'pages_deployment': 'not-run'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.output and args.output.exists():
        parser.error('Use a fresh receipt path')
    report = check()
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': report['status'], 'scope': report['scope'],
                      'files': len(report['files']), 'local_links': report['local_file_links_checked'],
                      'swift_fences_inventoried_not_compiled': len(report['swift_fences']),
                      'native_docc': 'not-run', 'pages_deployment': 'not-run'}, indent=2))


if __name__ == '__main__':
    main()
