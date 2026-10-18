# Focused benchmark correctness and measurement contract

## Graph and inputs

Tools/Benchmarks is an independent package with Swift-JSON 1.5.1 and swift-yyjson 0.6.0. Foundation uses the same selected native SDK/toolchain. Generate and audit its own lock and clean checkout revisions. No YYJSON dependency enters JSONVapor. Verify real public peer APIs; compile errors must produce exact diagnostics and a minimal proposed correction, not an invented API or dependency upgrade.

Explicit fixture preparation may fetch the immutable nativejson-benchmark commit/files already in UPSTREAM.json. Verify declared size and Git blob identity, then record SHA-256, provenance and attribution. Preparation should not replace a known fixture with unverified bytes. Retain VERIFIED.json with all byte identities.

Every run, including correctness, revalidates all requested inputs against immutable identity records before decoding. A missing, truncated, changed or wrong-commit fixture fails with a clear input error; no silent refetch or fallback. Test tamper/missing cases offline. Timed execution must not invoke network or fixture acquisition. Small deterministic adversarial controls belong in source; large upstream fixture bytes can remain locally cached and excluded from returns with exact acquisition recipes/hashes.

## Work boundaries and eligibility

| Lane | Measured work | Required gate |
|---|---|---|
| B1 | Same bytes to each peer's parser/value representation | Whole-document admission and declared semantic compatibility before timing |
| B2-S | Same deterministic synthetic bytes to one identical Swift model | Full model equality and consumed output, explicitly labeled synthetic |
| B2-T | Same original twitter bytes to one identical documented Swift model | Field/type/options/model coverage fixed and equivalent across peers |

Use twitter, citm_catalog and canada for B1 where supported. B1 representation/ownership costs can differ; report parser-plus-value construction rather than a pure parser speed claim. Serializing a peer value and reparsing with the exact engine is an unmeasured semantic gate. A round-trip mismatch may belong to representation or serialization, so classify the actual boundary instead of claiming the peer parser is wrong. Keep eligible/incompatible/unsupported/failed/not-run rows explicit. No ratio for ineligible or unmatched work.

Keep the synthetic typed control, with deterministic fixture/model hash. Add a real twitter DTO and document every decoded field/type, ignored/optional field policy, coding strategy and complete bytes-to-model boundary. Full observed DTO equality and deterministic model checksum are required. Do not silently use a different field subset for a slower peer.

Locate and pin the historical comparison's actual DTO/options/work boundary if available. If absent or mismatched, label B2-T as a local twitter-model benchmark and record historical reproduction as not established. Hardware/compiler differences remain visible. Do not copy old timings or claim identical numerical results.

Exact decimal values and scalar-distinct keys are separate domain tests, not automatic ordinary-peer requirements. Gate huge integers, 0.1, exponents, zero policy, scalar-distinct versus duplicate decoded keys, null and Unicode on deterministic controls. Preserve the exact oracle's scalar-key domain; avoid Swift String dictionary equality collapsing two keys before comparison. Document ordinary Float/Double projection and expected peer rejection/loss rather than rank unlike semantics.

## Result consumption

The current retainResult only extends a value's lifetime. Replace it with an observable deterministic sink/checksum that visits the complete admitted DOM/model, is retained in output and is checked against expected results. Keep this outside the declared timed interval, with native result construction inside it. Prevent a return value, parser call or model traversal from being optimized away; review optimized behavior or use an independently compiled opaque boundary when necessary. An annotation alone is not proof.

Record checksum scope and ordering policy. Exact key comparisons use scalar identity. The checksum must be reproducible and distinguish the adversarial controls. It is a correctness/consumption witness, not a cryptographic identity for fixtures; input SHA-256 remains separate. Account for full traversal's cache/thermal effects outside the interval and keep them equivalent across peers.

## Measurements

Freeze benchmark source, peer revisions, model, fixture bytes, options and binary for an entire measured run. Use Release with instrumentation off, native host architecture and the same host/toolchain for compared peers. Record compiler flags, binary hash, SDK/OS/CPU, power/thermal state, load observations, capacity and clock type.

Use bounded warmups and multiple balanced rounds. A reasonable default is three warmups and 20 measured samples per eligible peer, repeated over three rounds with deterministic rotation of engine order; retain the actual settings/order and explain deviations. Every raw row includes run/round/order, fixture and model hashes, peer identity, lane/work units, duration, observed checksum and eligibility. Warmups remain distinguishable from samples. Retain failures rather than dropping them.

Publish raw samples plus declared summary calculation, units and quantile rule. Disclose spread/outliers and host contention. Source/data verification, setup and output serialization remain outside the timed boundary and are described. Do not report wall-clock durations as CPU time, allocations, instruction counts or HTTP throughput. Dedicated instrumented lanes require separate scope and are deferred here.

Observe other host activity without stopping other projects. If the host is unsuitable, finish correctness and a frozen executable recipe, mark measured rows not-run and return CONDITIONAL. A correctness smoke run under load is not a controlled performance result. Source changes invalidate prior timing claims for changed lanes.

## Report and exit

Return machine-readable fixture/peer/model identity, correctness/eligibility and raw-sample files, a short source-backed interpretation and reproducible commands. Zero unsupported speed claims. GO requires actual matched eligible comparisons and consumed controlled Release samples. Incompatible peers retain their classified results; not-run NewCodable, schema/HTTP/allocations and V1 safety/platform gates remain explicit. No production/security/support inference follows from benchmark qualification.
