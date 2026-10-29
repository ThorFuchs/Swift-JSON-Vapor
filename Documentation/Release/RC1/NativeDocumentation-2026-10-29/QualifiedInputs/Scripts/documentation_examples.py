#!/usr/bin/env python3
"""Bind every README/DocC Swift fence to manifest checks or executable public examples."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from check_public_docs import markdown

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'Sources/JSONVapor/Documentation.docc'
SOURCE = ROOT / 'Examples/PublicConsumer/Sources/PublicConsumer/DocumentationExamples.swift'
INVENTORY = ROOT / 'Examples/PublicConsumer/DOCUMENTATION_EXAMPLES.json'

EXERCISES = {
    ('README.md', 2): '''guard try codec.parse(bytes) == value, value.objectValue?.count == 4 else {
    throw DocumentationFailure.contract("README exact/schema roundtrip")
}''',
    ('README.md', 3): '''try await withApplication(app) {
    var encoded = Data()
    var headers = Response().headers
    try content.requireEncoder(for: .json).encode(42, to: &encoded, headers: &headers, userInfo: [:])
    let decoded = try content.requireDecoder(for: .json).decode(Int.self, from: encoded, headers: headers, userInfo: [:])
    guard decoded == 42 else { throw DocumentationFailure.contract("README content registration") }
}''',
    ('ExactJSONAndHTTP.md', 0): '''guard value == roundtrip, value.objectValue?.count == 4 else {
    throw DocumentationFailure.contract("DocC exact roundtrip")
}''',
    ('ExactJSONAndHTTP.md', 1): '''let app = try Application()
try await withApplication(app) {
    registerExactEcho(on: app)
    guard app.routes.all.count == 1 else { throw DocumentationFailure.contract("route registration") }
    let input = Data(#"{"large":9007199254740993,"fraction":0.1}"#.utf8)
    let request = Request(method: .post, url: "/exact-echo", collectedBody: input)
    var response = try await app.routes.all[0].responder.respond(to: request)
    let output = try await response.body.collect()
    let codec = JSONVaporCodec()
    guard response.status == .ok, response.headers.contentType == .json,
          let output, try codec.parse(output) == codec.parse(input) else {
        throw DocumentationFailure.contract("public exact route responder")
    }
}''',
    ('TypedContentAndContext.md', 0): '''let app = try makeConfiguredApplication()
try await withApplication(app) {
    try await app.boot()
    guard app.state == .booted else { throw DocumentationFailure.contract("application boot") }
}''',
    ('TypedContentAndContext.md', 1): '''guard try codec.decode(Item.self, from: codec.encode(item)) == item,
      item.name == "sample" else { throw DocumentationFailure.contract("typed model roundtrip") }''',
    ('OfflineSchemaAndFailures.md', 0): '''let invalid = try JSONVaporCodec().parse(Data("-1".utf8))
guard try !schema.validate(invalid).isValid else { throw DocumentationFailure.contract("schema false") }
do {
    try schema.requireValid(invalid)
    throw DocumentationFailure.contract("schema rejection missing")
} catch JSONVaporSchemaError.invalid {
    // A completed semantic rejection; operational throws still propagate.
}''',
}


def normalized(text):
    return re.sub(r'\s+', '', text)


def generate():
    snippets, imports, functions, calls, used = [], set(), [], [], set()
    template = (ROOT / 'Examples/PublicConsumer/Package.swift').read_text()
    paths = [ROOT / 'README.md', *sorted(CATALOG.glob('*.md'))]
    for path in paths:
        _, blocks = markdown(path.read_text())
        swift = [b for b in blocks if b['language'] == 'swift']
        for ordinal, block in enumerate(swift):
            relative = path.relative_to(ROOT).as_posix()
            content = block['source']
            item = {'file': relative, 'swift_ordinal': ordinal, 'line': block['line'],
                    'sha256': hashlib.sha256(content.encode()).hexdigest()}
            if content.lstrip().startswith(('.package(', '.product(')):
                for line in content.splitlines():
                    if not line.strip(): continue
                    if '.package(path:' in normalized(line):
                        if '.package(path:' not in normalized(template):
                            raise ValueError('Missing independent consumer local package locator')
                    elif normalized(line.rstrip().rstrip(',')) not in normalized(template):
                        raise ValueError('Manifest fragment differs from real consumer: ' + line)
                item['kind'] = 'manifest-fragment-checked-against-real-consumer'
                snippets.append(item)
                continue
            key = (path.name, ordinal)
            if key not in EXERCISES:
                raise ValueError('Executable fence needs a reviewed runtime exercise: ' + str(key))
            used.add(key)
            lines = []
            for line in content.splitlines():
                if line.startswith('import '):
                    if line not in {'import Foundation', 'import JSON', 'import JSONVapor', 'import Vapor'}:
                        raise ValueError('Unexpected/private example import: ' + line)
                    imports.add(line); lines.append('')
                else:
                    lines.append(line)
            index = len(functions)
            body = '\n'.join('        ' + line if line else '' for line in lines)
            hook = '\n'.join('        ' + line if line else '' for line in EXERCISES[key].splitlines())
            functions.append(f'    private static func example{index}() async throws {{\n'
                             f'        #sourceLocation(file: {json.dumps(relative)}, line: {block["line"] + 1})\n'
                             + body + '\n        #sourceLocation()\n' + hook + '\n    }')
            calls += [f'        try await example{index}()',
                      '        print(' + json.dumps('DOCUMENTATION EXAMPLE PASS: ' + relative + '#' + str(ordinal)) + ')']
            item['kind'] = 'executable-example-with-runtime-exercise'
            snippets.append(item)
    if used != set(EXERCISES):
        raise ValueError('Stale or missing example exercises: ' + str(set(EXERCISES) - used))
    inventory = {'scope': 'Source synchronization and manifest-fragment checks; not native execution evidence',
                 'snippets': snippets, 'executable_examples': len(functions),
                 'manifest_fragments': len(snippets) - len(functions)}
    digest = hashlib.sha256(json.dumps(inventory, sort_keys=True).encode()).hexdigest()
    source = '// SPDX-License-Identifier: Apache-2.0\n// Generated by Scripts/documentation_examples.py; edit Markdown and reviewed exercises.\n'
    source += '// Inventory SHA-256: ' + digest + '\n' + '\n'.join(sorted(imports)) + '\n\n'
    source += '''enum DocumentationExamples {
    enum DocumentationFailure: Error {
        case contract(String)
        case cleanup(original: any Error, cleanup: any Error)
    }

    private static func withApplication(_ app: Application, check: () async throws -> Void) async throws {
        do {
            try await check()
        } catch {
            let original = error
            do { try await app.shutdown() }
            catch { throw DocumentationFailure.cleanup(original: original, cleanup: error) }
            throw original
        }
        try await app.shutdown()
        guard app.didShutdown else { throw DocumentationFailure.contract("application cleanup") }
    }

    static func run() async throws {
'''
    source += '\n'.join(calls) + '\n    }\n\n' + '\n\n'.join(functions) + '\n}\n'
    inventory['generated_source_sha256'] = hashlib.sha256(source.encode()).hexdigest()
    return source, inventory


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    source, inventory = generate()
    encoded = json.dumps(inventory, indent=2) + '\n'
    if args.write:
        SOURCE.write_text(source); INVENTORY.write_text(encoded)
    if SOURCE.read_text() != source or INVENTORY.read_text() != encoded:
        raise ValueError('Documentation/consumer drift; regenerate and review with --write')
    print(json.dumps({'status': 'source-synchronized', 'executable_examples': inventory['executable_examples'],
                      'manifest_fragments': inventory['manifest_fragments'], 'native_execution': 'not established by this check'}))


if __name__ == '__main__':
    main()
