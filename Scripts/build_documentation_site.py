#!/usr/bin/env python3
"""Prepare a local DocC Pages payload from qualified bytes; never deploys or claims publication."""
import argparse
import datetime
import hashlib
import html
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import unquote, urlsplit
import build_documentation
import qualify

ROOT = Path(__file__).resolve().parents[1]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_archive_manifest(archive, manifest):
    expected = {}
    for line in manifest.read_text().splitlines():
        digest, name = line.split('  ', 1)
        path = Path(name)
        if (not re.fullmatch('[0-9a-f]{64}', digest) or path.is_absolute()
                or '..' in path.parts or not path.parts or path.parts[0] != archive.name
                or name in expected):
            raise ValueError('Malformed/duplicated archive manifest member')
        expected[name] = digest
    actual = {}
    for path in archive.rglob('*'):
        if path.is_symlink(): raise ValueError('Symlink in qualified archive')
        if path.is_file(): actual[path.relative_to(archive.parent).as_posix()] = sha(path)
    if not expected or actual != expected: raise ValueError('Qualified archive file inventory/hash differs')


class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if value and name in {'href', 'src'}: self.links.append(value)


def local_file(site, base, url, current='/'):
    parts = urlsplit(url)
    if parts.scheme and parts.scheme not in {'https', 'http', 'mailto'}:
        raise ValueError('Unsafe URL scheme: ' + url)
    if parts.scheme or parts.netloc: return None
    if not parts.path: return None
    path = unquote(parts.path)
    if path.startswith('/'):
        if path != base and not path.startswith(base + '/'):
            raise ValueError('URL escapes project base: ' + url)
        relative = path[len(base):].lstrip('/')
    else:
        relative = str(Path(current).parent / path).lstrip('/')
    target = (site / relative).resolve()
    if not target.is_relative_to(site.resolve()): raise ValueError('Escaping site link: ' + url)
    if target.is_dir(): target = target / 'index.html'
    if not target.is_file(): raise ValueError('Missing site route/asset: ' + url)
    return target


def verify_site(site, base, channel_path, expected_guides):
    links = routes = 0
    for path in site.rglob('*'):
        if path.is_symlink() or (path.is_file() and path.stat().st_nlink > 1):
            raise ValueError('Linked file in Pages payload: ' + str(path.relative_to(site)))
        if path.is_file():
            content = path.read_bytes()
            if any(token in content for token in [b'/Users/', b'/private/tmp/', b'-----BEGIN PRIVATE KEY-----', b'-----BEGIN OPENSSH PRIVATE KEY-----']):
                raise ValueError('Private path/credential marker in served payload: ' + str(path.relative_to(site)))
        if path.is_file() and path.suffix == '.html':
            parser = Links(); parser.feed(path.read_text())
            for url in parser.links:
                if local_file(site, base, url, '/' + path.relative_to(site).as_posix()): links += 1
            routes += 1
    folder = site / channel_path
    indexed = set()
    index_path = folder / 'index/index.json'
    index = json.loads(index_path.read_text())
    def walk(value):
        if isinstance(value, dict):
            if isinstance(value.get('path'), str) and value['path'].startswith('/documentation/'):
                local_file(site, base, base + '/' + channel_path + value['path'] + '/')
                indexed.add(value['path'].lower())
            for child in value.values(): walk(child)
        elif isinstance(value, list):
            for child in value: walk(child)
    walk(index)
    for route in expected_guides:
        if route.lower() not in indexed: raise ValueError('Guide missing from navigator index: ' + route)
    if not indexed: raise ValueError('Empty DocC navigator index')
    data_routes = []
    for path in (folder / 'data/documentation').rglob('*.json'):
        route = '/' + path.relative_to(folder / 'data').with_suffix('').as_posix()
        local_file(site, base, base + '/' + channel_path + route + '/')
        data_routes.append(route)
    return {'html_routes': routes, 'local_links_assets_checked': links,
            'native_data_routes_checked': len(data_routes), 'navigator_routes_checked': len(indexed),
            'guides': expected_guides, 'privacy_and_no_linked_files': 'passed',
            'browser_acceptance': 'not established by static checks'}


def landing(base, channel, path, routes, source, examples):
    esc = html.escape
    cards = ''.join('<a class="card" href="' + esc(base + '/' + path + route + '/', quote=True)
                    + '"><h2>' + esc(title) + '</h2><span>Read the guide →</span></a>' for title, route in routes.items())
    label = 'Local development preview' if channel == 'development' else 'Local candidate preview'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>JSONVapor documentation — local preview</title><style>
:root{{color-scheme:light dark;--bg:#f7f9fc;--surface:#fff;--text:#17233a;--muted:#43556c;--line:#d8e1ed;--link:#174ca0}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:17px/1.6 system-ui,sans-serif}}
.wrap{{max-width:1100px;margin:auto;padding:0 28px}}header{{border-bottom:1px solid var(--line);background:var(--surface)}}
nav{{display:flex;align-items:center;justify-content:space-between;gap:24px;min-height:84px}}a{{color:var(--link);text-underline-offset:4px}}
a:focus-visible{{outline:3px solid var(--link);outline-offset:5px}}nav a{{padding:12px 0}}.brand{{font-size:22px;font-weight:750;text-decoration:none;color:var(--text)}}
.skip{{position:absolute;left:12px;top:-80px;background:var(--surface);padding:12px;z-index:2}}.skip:focus{{top:8px}}
main{{padding-top:58px;padding-bottom:58px}}.eyebrow{{color:var(--muted);font-size:14px;font-weight:700;letter-spacing:.08em;text-transform:uppercase}}
h1{{font-size:clamp(36px,5.8vw,62px);line-height:1.1;letter-spacing:-.045em;max-width:850px;margin:20px 0}}.lead{{font-size:21px;color:var(--muted);max-width:800px}}
.status{{border-left:4px solid var(--link);padding:8px 20px;margin:30px 0;background:var(--surface)}}.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin:30px 0}}
.card{{display:block;padding:26px;border:1px solid var(--line);border-radius:12px;background:var(--surface);text-decoration:none}}.card:hover{{border-color:var(--link)}}.card h2{{margin:0 0 12px;color:var(--text);font-size:21px}}.card span{{font-size:15px}}
.reference{{display:inline-block;margin:8px 0;padding:13px 20px;background:var(--link);color:#fff;border-radius:8px;font-weight:650;text-decoration:none}}
.details{{color:var(--muted);max-width:850px}}code{{font-size:.9em;overflow-wrap:anywhere}}footer{{border-top:1px solid var(--line);padding:24px 0;color:var(--muted);font-size:14px}}
@media(prefers-color-scheme:dark){{:root{{--bg:#101a2b;--surface:#19263a;--text:#edf3fc;--muted:#bdcce0;--line:#3c4d64;--link:#94c0ff}}.reference{{color:#10203b}}}}
@media(max-width:650px){{.wrap{{padding:0 20px}}nav{{flex-wrap:wrap;padding:12px 0;gap:8px 20px}}main{{padding-top:36px}}.grid{{grid-template-columns:1fr}}.lead{{font-size:19px}}}}
</style></head><body><a class="skip" href="#content">Skip to documentation</a>
<header><nav class="wrap" aria-label="Main navigation"><a class="brand" href="{esc(base, quote=True)}/">JSONVapor</a>
<a href="{esc(base, quote=True)}/{esc(path, quote=True)}/documentation/jsonvapor/">API reference</a><a href="#guides">Guides</a></nav></header>
<main id="content" tabindex="-1" class="wrap"><div class="eyebrow">{label}</div><h1>Exact JSON.<br>Explicit boundaries.</h1>
<p class="lead">An opt-in Vapor companion for exact decimal values, scalar-distinct keys, deliberate Codable models and reusable offline schema validation.</p>
<p>Swift-JSON 1.9.0 · Vapor 5.0.0-beta.4 · macOS 27</p>
<div class="status"><strong>RC1 engineering preview — release not approved.</strong><br>
No published adapter release metadata is configured for this local preview. Native DocC and {examples} public examples passed for the recorded inputs; sanitizer, native Linux and release gates remain separate.</div>
<a class="reference" href="{esc(base, quote=True)}/{esc(path, quote=True)}/documentation/jsonvapor/">Explore the API reference →</a>
<section id="guides" aria-label="Usage guides"><div class="grid">{cards}</div></section>
<section class="details"><h2>Read the contract before choosing a path</h2><p>Exact JSON preserves mathematical numbers and decoded Unicode scalar identity. Typed models declare narrowing. Transport, parsing, writing and schema work have independent finite limits; the host owns status and redaction policy.</p>
<p>Documentation source: <code>{esc(source)}</code>. This preview serves only the reviewed static documentation payload. It is not a public Pages deployment.</p>
<p><a href="{esc(base, quote=True)}/build-info.json">Source and build information</a></p></section></main>
<footer><div class="wrap">JSONVapor · Apache-2.0 original work · Local documentation qualification</div></footer></body></html>'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', type=Path, required=True)
    parser.add_argument('--docc-result', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--base-path', required=True)
    parser.add_argument('--channel', choices=['development', 'candidate'], default='development')
    parser.add_argument('--version', default='0.1.0-rc.1')
    args = parser.parse_args()
    base = args.base_path.rstrip('/')
    if not re.fullmatch(r'(?:/[A-Za-z0-9_-]+)+', base): parser.error('Supply a project base without escaping segments')
    if not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?', args.version): parser.error('Unsupported preview version')
    output = args.output.absolute()
    if output.exists(): parser.error('Use a fresh output directory')
    output.mkdir(parents=True)
    report = {'status': 'failed', 'scope': 'Local native static-hosting transformation and payload checks; browser and public deployment remain separate',
              'date': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'channel': args.channel, 'base_path': base}
    try:
        native = json.loads(args.docc_result.read_text())
        if native['status'] != 'passed' or native['coverage']['errors']: raise ValueError('Qualified native DocC required')
        archive = Path(native['archive_path']); catalog = native['catalog']
        if sha(Path(catalog['archive'])) != catalog['sha256'] or sha(Path(catalog['file_manifest'])) != catalog['file_manifest_sha256']:
            raise ValueError('Qualified archive/manifest identity differs')
        verify_archive_manifest(archive, Path(catalog['file_manifest']))
        for name, digest in native['source_hashes'].items():
            if sha(ROOT / name) != digest: raise ValueError('Native documentation source changed: ' + name)
        profile = json.loads(args.profile.read_text()); qualify.validate_profile(profile)
        docc = Path(profile['compiler']).parent / 'docc'
        if sha(docc) != native['tools']['docc']['sha256']: raise ValueError('Native DocC tool changed')
        env, _, _ = qualify.selected_environment(profile, os.environ)
        site = output / 'site'; site.mkdir()
        channel = 'development' if args.channel == 'development' else 'releases/' + args.version
        destination = site / channel
        argv = [str(docc), 'process-archive', 'transform-for-static-hosting', str(archive),
                '--output-path', str(destination), '--hosting-base-path', base + '/' + channel]
        command = subprocess.run(argv, capture_output=True, text=True, env=env, timeout=180)
        log = output / 'transform.log'; log.write_text(command.stdout + command.stderr)
        report['transform'] = {'argv': argv, 'exit_status': command.returncode, 'log_sha256': sha(log)}
        if command.returncode: raise ValueError('Native static transformation failed')
        # This DocC build transforms deep routes but leaves its template root index
        # with absolute /js, /css and favicon URLs. Replace only that unused shell;
        # compiled documentation routes and their correct base URLs stay native.
        module_url = html.escape(base + '/' + channel + '/documentation/jsonvapor/', quote=True)
        (destination / 'index.html').write_text('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>JSONVapor reference</title></head><body><h1>JSONVapor reference</h1>'
            '<p><a href="' + module_url + '">Open the API reference</a></p></body></html>')
        routes = {}
        titles = {'Exact JSON and HTTP', 'Typed content and context', 'Offline schemas and failures', 'Resources and cancellation'}
        for path in (destination / 'data/documentation').rglob('*.json'):
            value = json.loads(path.read_text()); title = value.get('metadata', {}).get('title')
            if title in titles:
                routes[title] = '/' + path.relative_to(destination / 'data').with_suffix('').as_posix()
        if set(routes) != titles: raise ValueError('Missing/ambiguous native guide inventory')
        commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
        digest = hashlib.sha256(json.dumps(native['source_hashes'], sort_keys=True).encode()).hexdigest()
        metadata = {'product': 'JSONVapor', 'channel': args.channel, 'planned_candidate': args.version,
                    'source_commit': commit, 'source_content_sha256': digest,
                    'working_tree_dirty': bool(subprocess.check_output(['git', 'status', '--porcelain'], cwd=ROOT, text=True)),
                    'native_docc_result_sha256': sha(args.docc_result), 'native_archive_sha256': catalog['sha256'],
                    'public_examples_executed': native['executed_examples']['executable_examples'],
                    'published_release_metadata': None, 'public_deployment': 'not-run', 'candidate_readiness': 'not-approved'}
        (site / 'build-info.json').write_text(json.dumps(metadata, indent=2) + '\n')
        (site / '.nojekyll').write_text('')
        (site / 'index.html').write_text(landing(base, args.channel, channel, routes, commit[:12] + ' / content ' + digest[:12], metadata['public_examples_executed']))
        report['checks'] = verify_site(site, base, channel, list(routes.values()))
        files = {p.relative_to(site).as_posix(): sha(p) for p in sorted(site.rglob('*')) if p.is_file()}
        manifest = output / 'site.MANIFEST.sha256'; manifest.write_text(''.join(h + '  ' + name + '\n' for name, h in files.items()))
        transport = build_documentation.package_archive(site, output, 'JSONVapor-Pages-preview', 'transport.MANIFEST.sha256')
        report.update(site=str(site), channel_path=channel, native_result_sha256=sha(args.docc_result),
                      file_manifest=str(manifest), file_manifest_sha256=sha(manifest), files=files,
                      transport=transport,
                      public_metadata=metadata, status='passed', browser_acceptance='not-run', pages_deployment='not-run')
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        report['error'] = str(error)
    (output / 'RESULT.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({k: report[k] for k in ['status', 'scope', 'error'] if k in report}, indent=2))
    return 0 if report['status'] == 'passed' else 1


if __name__ == '__main__': raise SystemExit(main())
