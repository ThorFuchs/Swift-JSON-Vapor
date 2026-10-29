#!/usr/bin/env python3
"""TEST ONLY: negative controls for documentation checks; never native qualification."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import build_documentation as native
import build_documentation_site as site
import documentation_examples as examples


class DocumentationControls(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='jsonvapor-doc-control-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def payload(self):
        root = self.root / 'site'; root.mkdir()
        folder = root / 'development'
        (folder / 'index').mkdir(parents=True)
        (folder / 'data/documentation').mkdir(parents=True)
        (folder / 'documentation/guide').mkdir(parents=True)
        (folder / 'documentation/guide/index.html').write_text('<a href="/Project/">Home</a>')
        (root / 'index.html').write_text('<a href="/Project/development/documentation/guide/">Guide</a>')
        (folder / 'index/index.json').write_text(json.dumps({'path': '/documentation/guide'}))
        (folder / 'data/documentation/guide.json').write_text('{}')
        return root

    def check_payload(self, root):
        return site.verify_site(root, '/Project', 'development', ['/documentation/guide'])

    def test_valid_minimal_payload(self):
        self.assertEqual(self.check_payload(self.payload())['native_data_routes_checked'], 1)

    def test_project_escape_and_traversal(self):
        root = self.payload()
        for url in ['/favicon.ico', '/Project/../../secret', 'javascript:alert(1)']:
            with self.subTest(url=url), self.assertRaises(ValueError):
                site.local_file(root, '/Project', url)

    def test_missing_asset(self):
        root = self.payload()
        (root / 'index.html').write_text('<script src="/Project/missing.js"></script>')
        with self.assertRaisesRegex(ValueError, 'Missing site route/asset'): self.check_payload(root)

    def test_missing_deep_route(self):
        root = self.payload()
        (root / 'development/documentation/guide/index.html').unlink()
        with self.assertRaises(ValueError): self.check_payload(root)

    def test_missing_navigator_guide(self):
        root = self.payload()
        (root / 'development/index/index.json').write_text('{}')
        with self.assertRaisesRegex(ValueError, 'Guide missing'): self.check_payload(root)

    def test_private_bytes_in_nontext_extension(self):
        root = self.payload(); (root / 'unexpected.bin').write_bytes(b'/Users/example/private')
        with self.assertRaisesRegex(ValueError, 'Private path'): self.check_payload(root)

    def test_symlink(self):
        root = self.payload(); (root / 'linked').symlink_to(root / 'index.html')
        with self.assertRaisesRegex(ValueError, 'Linked file'): self.check_payload(root)

    def test_transport_preserves_native_names_and_bytes(self):
        folder = self.root / 'native'; folder.mkdir()
        (folder / 'init(_:codec:).json').write_bytes(b'{"test_only":true}')
        result = native.package_archive(folder, self.root)
        self.assertEqual(result['file_count'], 1)
        first = Path(result['archive']).read_bytes()
        self.assertEqual(native.package_archive(folder, self.root)['sha256'], result['sha256'])
        self.assertEqual(Path(result['archive']).read_bytes(), first)

    def test_archive_manifest_rejects_extra_missing_corrupt_duplicate_and_escape(self):
        folder = self.root / 'native'; folder.mkdir()
        path = folder / 'value.json'; path.write_text('{"test_only":true}')
        packed = native.package_archive(folder, self.root)
        manifest = Path(packed['file_manifest']); original = manifest.read_text()
        site.verify_archive_manifest(folder, manifest)
        for text in [original + original, original.replace('native/value.json', '../value.json')]:
            manifest.write_text(text)
            with self.assertRaises(ValueError): site.verify_archive_manifest(folder, manifest)
        manifest.write_text(original)
        extra = folder / 'extra.json'; extra.write_text('{}')
        with self.assertRaises(ValueError): site.verify_archive_manifest(folder, manifest)
        extra.unlink(); path.write_text('{}')
        with self.assertRaises(ValueError): site.verify_archive_manifest(folder, manifest)
        path.unlink()
        with self.assertRaises(ValueError): site.verify_archive_manifest(folder, manifest)

    def graph(self):
        symbols = []
        for i, path in enumerate(sorted((native.ROOT / 'Sources/JSONVapor').glob('*.swift'))):
            title = ['parseExactJSON(using:)', 'useJSONVapor(_:)', 'test2', 'test3', 'test4'][i]
            symbols.append({'identifier': {'precise': 'TEST_ONLY_' + str(i)}, 'accessLevel': 'public',
                'kind': {'identifier': 'swift.method'}, 'location': {'uri': path.as_uri()},
                'names': {'title': title}, 'pathComponents': [title],
                'declarationFragments': [{'spelling': 'func sample(value: Int) throws -> Int'}],
                'functionSignature': {'parameters': [{'name': 'value'}], 'returns': [{'spelling': 'Int'}]},
                'docComment': {'lines': [{'text': text} for text in ['TEST ONLY useful summary.',
                    '- Parameter value: Test argument.', '- Throws: Test error.', '- Returns: Test result.']]}})
        return {'symbols': symbols}

    def check_graph(self, graph):
        path = self.root / 'TEST_ONLY.symbols.json'; path.write_text(json.dumps(graph))
        return native.coverage(self.root)

    def test_coverage_missing_parameter_throws_return_summary(self):
        graph = self.graph()
        self.assertEqual(self.check_graph(graph)['errors'], [])
        for line, expected in [(0, 'missing summary'), (1, 'missing parameter value'),
                               (2, 'missing throws contract'), (3, 'missing return contract')]:
            broken = copy.deepcopy(graph)
            if line == 0: broken['symbols'][0]['docComment']['lines'][0]['text'] = ''
            else: broken['symbols'][0]['docComment']['lines'].pop(line)
            with self.subTest(expected=expected):
                self.assertTrue(any(expected in error for error in self.check_graph(broken)['errors']))

    def test_coverage_rejects_missing_source_and_external_extension(self):
        graph = self.graph(); graph['symbols'].pop()
        with self.assertRaisesRegex(ValueError, 'every shipping source'): self.check_graph(graph)
        graph = self.graph(); graph['symbols'][0]['names']['title'] = 'wrong'
        with self.assertRaisesRegex(ValueError, 'Missing public extension'): self.check_graph(graph)

    def test_unreviewed_or_changed_example_rejected(self):
        with patch.dict(examples.EXERCISES, {}, clear=True), self.assertRaisesRegex(ValueError, 'reviewed runtime exercise'):
            examples.generate()


if __name__ == '__main__': unittest.main(verbosity=2)
