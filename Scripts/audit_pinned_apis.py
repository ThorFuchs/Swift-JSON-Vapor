#!/usr/bin/env python3
"""Retain exact published API sources and hashes from the qualification cache."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / '.qualification/2026-10-18'
CACHE = EVIDENCE / 'cache/swiftpm/repositories'
PACKAGES = [
    ('Swift-JSON', 'Swift-JSON-*', '1.5.1', '0dc4e1991e8320edcbc666d4f5bac1b13e181b01', [
        'Package.swift', 'LICENSE', 'Sources/JSON/Codec/JSONParser.swift',
        'Sources/JSON/Codec/JSONWriter.swift', 'Sources/JSON/Coding/JSONCodingStrategies.swift',
        'Sources/JSON/Coding/JSONValueEncoder.swift', 'Sources/JSON/Coding/JSONValueDecoder.swift',
        'Sources/JSONSchema/Compilation/JSONSchemaCompiler.swift',
        'Sources/JSONSchema/Compilation/CompiledJSONSchema.swift',
        'Sources/JSONSchema/Document/JSONSchemaDocument.swift',
        'Sources/JSONSchema/Limits/JSONSchemaOptions.swift',
    ]),
    ('Vapor', 'vapor-*', '5.0.0-beta.4', '88754c79b3bb298e2ff2765b092691aae8c757b1', [
        'Package.swift', 'LICENSE', 'Sources/Vapor/Content/ContentCoders.swift',
        'Sources/Vapor/Content/ContentConfiguration.swift', 'Sources/Vapor/Response/Response.swift',
        'Sources/Vapor/Request/Request.swift', 'Sources/Vapor/Request/Request+Body.swift',
        'Sources/Vapor/Application.swift', 'Sources/VaporTesting/withApp.swift',
    ]),
]
records = []
for name, pattern, tag, expected, paths in PACKAGES:
    repositories = list(CACHE.glob(pattern))
    if len(repositories) != 1:
        raise SystemExit('Expected one cached repository for ' + name)
    repository = repositories[0]
    def git(*arguments):
        return subprocess.check_output(['git', '--git-dir=' + str(repository), *arguments])
    commit = git('rev-parse', tag + '^{commit}').decode().strip()
    assert commit == expected, (name, commit)
    files = {}
    for path in paths:
        try:
            data = git('show', commit + ':' + path)
        except subprocess.CalledProcessError:
            files[path] = {'status': 'path-not-present-at-pin'}
            continue
        target = EVIDENCE / 'UPSTREAM' / name / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        files[path] = {'sha256': hashlib.sha256(data).hexdigest(), 'bytes': len(data)}
    records.append({'name': name, 'tag': tag, 'commit': commit, 'files': files})
report = {'status': 'published-source-inspection-only', 'packages': records,
          'native_integration_pass': False}
(EVIDENCE / 'upstream-api-sources.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
