#!/usr/bin/env python3
"""Fetch immutable nativejson-benchmark fixtures and verify Git blob identities.

Network is used ONLY in this preparation command, never during benchmark runs.
No fetched large fixtures are committed or included in the bootstrap archive.
"""
from __future__ import annotations
import hashlib
import json
import pathlib
import os
import tempfile
import datetime
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIXTURES = ROOT / 'Fixtures'
INDEX = json.loads((FIXTURES / 'UPSTREAM.json').read_text(encoding='utf-8'))
BASE = 'https://raw.githubusercontent.com/miloyip/nativejson-benchmark/' + INDEX['upstream_commit'] + '/'

def main() -> None:
    results = []
    for record in INDEX['fixtures']:
        path = FIXTURES / record['file']
        existed = path.exists()
        if existed:
            data = path.read_bytes()
        else:
            req = urllib.request.Request(BASE + record['path'], headers={'User-Agent':'Swift-JSON-Vapor-fixture-verifier'})
            with urllib.request.urlopen(req, timeout=45) as handle:
                data = handle.read(record['size_bytes'] + 1)
        blob_sha = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        if len(data) != record['size_bytes'] or blob_sha != record['git_blob_sha1']:
            raise SystemExit('Fixture identity mismatch: ' + record['file'])
        if not existed:
            with tempfile.NamedTemporaryFile(dir=FIXTURES, prefix='.verified-', delete=False) as temporary:
                temporary.write(data)
                prepared = pathlib.Path(temporary.name)
            os.replace(prepared, path)
        results.append({**record,'sha256':hashlib.sha256(data).hexdigest()})
        print(f"verified {record['file']}: {len(data)} bytes")
    report={'source':INDEX['upstream_repository'],'commit':INDEX['upstream_commit'],'fixtures':results,
            'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
            'preparation_only':True,'network_allowed_only_here':True}
    (FIXTURES / 'VERIFIED.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print('Preparation complete; local VERIFIED.json contains byte hashes.')

if __name__ == '__main__':
    main()
