#!/usr/bin/env python3
"""Static repository bootstrap checks; does not claim native Swift compilation."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
manifest=(ROOT/'Package.swift').read_text()
assert '// swift-tools-version: 6.4' in manifest
assert 'exact: "1.5.1"' in manifest
assert 'exact: "5.0.0-beta.4"' in manifest
assert '.library(name: "JSONVapor", targets: ["JSONVapor"])' in manifest
assert 'YYJSON' not in manifest and 'swift-yyjson' not in manifest
assert '.macOS("27.0")' in manifest
for p in ['README.md','AGENTS.md','CODEX_KICKOFF.md','KICKOFF_PROMPT.md',
          'Sources/JSONVapor/JSONVaporCodec.swift',
          'Sources/JSONVapor/JSONVaporContentCoder.swift',
          'Sources/JSONVapor/JSONVaporResponse.swift',
          'Sources/JSONVapor/JSONVaporSchema.swift',
          'Tests/JSONVaporTests/JSONVaporHTTPTests.swift',
          'Examples/VaporServer/Package.swift',
          'Tools/Benchmarks/Package.swift',
          'Tools/Benchmarks/Fixtures/UPSTREAM.json']:
    assert (ROOT/p).is_file(), p
pins=json.loads((ROOT/'Documentation/Qualification/BASELINE.json').read_text())
assert pins['production_release_approved'] is False
assert pins['benchmarks_isolated'] is True
fixture=json.loads((ROOT/'Tools/Benchmarks/Fixtures/UPSTREAM.json').read_text())
assert len(fixture['fixtures'])==3
for f in fixture['fixtures']:
    assert len(f['git_blob_sha1'])==40 and f['size_bytes']>100_000
print('STATIC BOOTSTRAP CHECK: PASS (no compile/runtime evidence)')
print('Source .swift files:',len(list(ROOT.rglob('*.swift'))))
