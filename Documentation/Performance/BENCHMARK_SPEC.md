# Reproducible small comparison — truth before speed

## Peer baseline

The public [Vapor issue #3598](https://github.com/vapor/vapor/issues/3598), dated 10–12 Oct 2026, compares Foundation JSONDecoder, swift-yyjson and experimental NewJSONDecoder on an Apple M6 and Ubuntu/EPYC. Maintainers expect to adopt NewCodable when available, and already support opt-in coders. We should complement that effort, not position our work as an approved core replacement.

The original `twitter.json`, `citm_catalog.json` and `canada.json` inputs come from `miloyip/nativejson-benchmark` at pinned revision `478d5727c2a4048e835a29c65adecc7d795360d5`. `Tools/Benchmarks/Scripts/fetch_fixtures.py` checks Git blob hash and size; its generated `VERIFIED.json` records SHA-256 for each fetched byte sequence. The large originals are not bundled here.

## Benchmark phases

| Lane | Input | Compared APIs | Status |
|---|---|---|---|
| B1 DOM construction | Exact upstream fixture bytes | JSONParser, YYJSONValue, Foundation JSONSerialization | Harness drafted, unexecuted |
| B2 Codable decode | Generated homogeneous JSON model | JSONParser+JSONValueDecoder, YYJSONDecoder, Foundation JSONDecoder | Harness drafted, unexecuted |
| B3 NewCodable | Same B2 model under pinned prototype/actual SDK | Experimental NewJSONDecoder | Not implemented; **NOT-RUN** row |
| B4 schema | Source-backed compiled plan, repeated requests | Swift-JSON's own schema policies, baseline models without schema (classified distinct) | Proposed only |
| B5 full Vapor HTTP | Post/response, HTTP middleware, body admission | Native JSONVapor vs configured Foundation/YYJSON | Proposed only |

Never claim B1 vs B2 is a fair decoder comparison. yyjson's raw C parser measurement is not equivalent to its Swift Codable decoder. Swift-JSON's strict duplicate rejection, exact decimals and resource quotas do not match every alternative; incompatible fixture rows must be flagged, not silently dropped or coerced to different data.

## Method and proof

- Public source commits, package locks, fixture hashes, exact commands and environmental preflight.
- One host at a time; record model, CPU architecture, OS, compiler, thermal/power state and sampler.
- Debug fixtures for correctness; Release optimized measurements after repeated warmup; multiple samples and percentile distribution.
- Include guard against work elision; retain produced values and assert complete exact semantic round-trip where meaningful.
- Separate parser-allocations, native typed decoder work, output formatting, schema compilation/evaluation and HTTP overhead.
- `DispatchTime` wall times are *not* CPU cycle counts or allocations; separate profilers required for those claims.
- Measurement under a loaded CI runner cannot be described as controlled quiet-host throughput.
- Source changes invalidate inherited performance claims. Reject comparisons on unequal bytes, unsupported semantics, unreviewed allocation accounting or failed correctness gates.

The focused demo is for developers to reproduce relevant local behavior—not a leaderboard and not a substitute for the user's EngineBench cross-language laboratory.
