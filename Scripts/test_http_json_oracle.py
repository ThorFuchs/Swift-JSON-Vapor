#!/usr/bin/env python3
"""Synthetic oracle regression controls; never native/server qualification."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
from http_json_oracle import exact, equivalent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists(), 'Use a fresh receipt'
    rows = []
    rejected = {
        'duplicate-literal': b'{"a":1,"a":2}',
        'duplicate-escaped': b'{"a":1,"\\u0061":2}',
        'duplicate-supplementary': '{"🧪":1,"\\uD83E\\uDDEA":2}'.encode(),
        'nested-duplicate': b'{"outer":{"a":1,"a":2}}',
        'nan': b'NaN', 'infinity': b'Infinity', 'negative-infinity': b'-Infinity',
        'nested-nan': b'{"x":[NaN]}', 'invalid-utf8': b'"\xff"',
        'unpaired-high': b'"\\uD800"', 'unpaired-low': b'"\\uDC00"',
        'unpaired-key': b'{"\\uD800":1}', 'nested-unpaired': b'["\\uD800"]',
        'trailing-document': b'{} {}', 'trailing-junk': b'{}x',
        'leading-zero': b'01', 'leading-plus': b'+1', 'missing-fraction': b'1.',
        'missing-exponent': b'1e', 'trailing-comma': b'[1,]',
        'control-character': b'"\x01"', 'bom': b'\xef\xbb\xbf{}',
    }
    for name, raw in rejected.items():
        try:
            exact(raw)
        except (ValueError, UnicodeError):
            rows.append({'case': name, 'expectation': 'rejected', 'status': 'passed'})
        else:
            raise AssertionError('Invalid JSON accepted: ' + name)
    comparisons = [
        ('false-versus-zero', b'false', b'0', False),
        ('true-versus-one', b'true', b'1', False),
        ('nested-kind-mismatch', b'{"x":[false]}', b'{"x":[0]}', False),
        ('null-versus-absent', b'{"x":null}', b'{}', False),
        ('string-versus-number', b'"1"', b'1', False),
        ('large-integer-neighbor', b'9007199254740993', b'9007199254740992', False),
        ('fraction-neighbor', b'0.1', b'0.10000000000000001', False),
        ('array-order', b'[1,2]', b'[2,1]', False),
        ('scalar-distinct-keys', '{"é":1}'.encode(), b'{"e\\u0301":1}', False),
        ('scalar-distinct-values', '"é"'.encode(), b'"e\\u0301"', False),
        ('mathematical-zero', b'-0', b'0.0', True),
        ('exponent-equivalence', b'1e400', b'10e399', True),
        ('object-order', b'{"a":1,"b":2}', b'{"b":2.0,"a":1e0}', True),
        ('supplementary-escape', '"🧪"'.encode(), b'"\\uD83E\\uDDEA"', True),
        ('coexisting-scalar-keys', '{"é":1,"e\\u0301":2}'.encode(),
         b'{"e\\u0301":2,"\\u00e9":1}', True),
    ]
    for name, left, right, expected in comparisons:
        assert equivalent(exact(left), exact(right)) is expected, name
        rows.append({'case': name, 'expectation': 'equal' if expected else 'distinct', 'status': 'passed'})
    report = {'status': 'passed', 'scope': 'TEST_ONLY synthetic strict JSON oracle controls; no HTTP/server execution',
              'time_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'case_count': len(rows), 'cases': rows,
              'sources': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in [Path(__file__), Path(__file__).with_name('http_json_oracle.py')]}}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': 'passed', 'test_only_cases': len(rows)}))


if __name__ == '__main__':
    main()
