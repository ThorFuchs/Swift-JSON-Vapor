# Mismatch and measurement evidence

The final native Release binary SHA-256 is 83287f1b879edcc936f867ba4f1d043d0479cf5860f8d727e56dd08564895832. RUN_INPUTS.json SHA-256 is c14c888de9cc52b47949ce761dca2cb2780472c86cde23653fdaf36d6f6f96a9. Model SHA-256 remains 32cb76d29e825a523cfb6f543cc3220ee664f1df8b4ac384d0155c890adbb5b7; options SHA-256 remains 20003e7586a76eeae780e20b738cae58984ac837ea084a8dd880ac6ea7f1e2b2. Genuine benchmark lock remains bdb17dd374d3a363247e115a79ec08c2c2057f752f09b7a8959f396ed66a1711. Source maps bind all actual native and Python inputs to both phases of the successful Release build. The G1 witness binary/inputs are separately preserved as earlier evidence, superseded by this final build.

| B1 exclusion | Exact structured path (display shorthand) | Original admitted token | Public roundtrip token |
|---|---|---|---|
| Foundation / Twitter | search_metadata.completed_in | 0.087 | 0.086999999999999994 |
| YYJSON / Canada | features[0].geometry.coordinates[0][0][0] | -65.613616999999977 | -65.61361699999998 |

MISMATCHES.json retains every member's UTF8 hex and Unicode scalar sequence, array indices, exact normalized decimal values, source fixture/peer/options/source/binary identities and reduced-input hash. Walking uses ordered arrays and UTF8-sorted JSONKey members, with scalar-exact key matching and raw UTF8 string comparison. It never projects the oracle into a Swift String dictionary. The e+combining-acute versus composed-é control proves the first mismatch retains their distinct member identity. Reports are bounded to one first mismatch and a ≤1,024-byte reduced input / ≤64-step path. Numeric originalLexeme is a public engine property from admitted input; no source byte offset/span is invented.

Each representative numeric token is independently serialized with its admitted lexeme and rerun through the same peer construction/public serialization/exact readmission pipeline. The result differs from the exact input and equals the original pipeline's observed leaf and full checksum. This is a concrete pipeline reproducer; it does not attribute the loss to a parser alone or force eligibility.

| Work | Swift-JSON | Foundation | YYJSON |
|---|---|---|---|
| B1 original Twitter | eligible | incompatible roundtrip | eligible |
| B1 original CITM | eligible | eligible | eligible |
| B1 original Canada | eligible, declared finite policy | eligible | incompatible roundtrip |
| B2-S synthetic 1,024 records | eligible | eligible | eligible |
| B2-T local original-Twitter model | eligible | eligible | eligible |

Thirteen eligible pairs and two exclusions remain unchanged. The Canada default balanced resource witness still fails parsing/numericWorkUnits at attempted 1,000,001 against 1,000,000; benchmark parsing/readmission changes only that finite ceiling to 8,000,000. No default-profile throughput or resource-budget parity is claimed. Typed models still use identical complete bytes/options and full DTO equality/consumption, including 100 Twitter statuses and 5,314 independently audited modeled field visits. B2-T is a local projection, not verified historical reproduction.

Construction/decoding is inside the prospective DispatchTime interval. Full semantic/DTO validation, serialization/readmission, observable complete consumption, result destruction/cleanup and output writing are outside it in the actual implementation. Those operations affect caches and thermal state. Optimized executable imports/call sites corroborate separate BenchmarkCore constructors and sinks. Source/fixture identities use cryptographic hashes; FNV-1a is only a noncryptographic complete-consumption witness, supplemented by full equality.

The immutable expected plan derives all pairs/expected full Consumption from frozen successful correctness, checks the entire regenerated schedule and binds source/binary/model/options/fixture/peer identities. Every default tuple is specified: three rounds × (three warmups + 20 samples) × 13 pairs = 117 warmups + 780 samples = 897 rows. Schedule rows contain no durations. The raw validator checks exact ordered tuples, uniqueness/completeness through that sequence, settings/header/completion/qualification identities, full consumed counts/checksum, UInt64 durations and strict JSONL. Zero integer duration is retained if the monotonic clock returns equal readings; nanosecond units are not a claim of 1 ns hardware accuracy.

Qualification is a separate read-only QUALIFICATION-<content SHA-256>.json bound to raw bytes, immutable plan, native exit/completion and before/sampling/during/after evidence. Source/fixture/binary bytes are checked live before/after execution. The summary command requires that receipt; final measured status refers to qualification and summary hashes only after both validate. Missing, stale, invalidated, failed, writable or mixed evidence produces no publishable summary. All raw failure output is retained.

Forty-one test-only cases exercise the boundary; the valid fixture has 117 literal warmup and 780 literal sample-shaped rows with expected nearest-rank p50=19, p90=33, q25=12, q75=27, min=0 and max=39. These are manufactured integer test values, **not timing results**. Their fabricated host records and test-only summary remain under LOGS/TEST_ONLY; normal summary entry rejects them without explicit test mode and namespace. No synthetic data is relabeled as native evidence.

One actual admission at 17:13:26 UTC refused the native measured path: load 9.89/18.04/26.18 falling to 9.42/17.81/26.05 on ten logical CPUs, plus competing CPU activity >20%. Free capacity was 1,770,016,768–1,771,642,880 bytes. Current thresholds remain all load averages ≤25% CPU count, ≥1 GB free, AC/no recorded thermal warning and no competing process >20% CPU. Only an actual owned benchmark PID can be excluded after launch. No measured launch occurred; sampling/during/after runtime witnesses, native qualification and raw-to-summary chain are **not-run**, with zero native durations and no native statistics or ratios. Summary calculations remain nearest rank sorted[ceil(p*n)-1] with no outlier removal. No CPU/allocation/instruction/schema/HTTP/safety/platform/historical speed inference follows.
