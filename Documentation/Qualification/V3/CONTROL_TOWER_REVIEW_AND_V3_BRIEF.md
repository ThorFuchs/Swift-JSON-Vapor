# Swift JSON Vapor V2 review and V3 briefing

19 October 2026 · Review of the return labeled 18 October 2026

**Accept V2's benchmark source, native correctness and eligibility evidence. Keep overall disposition CONDITIONAL: no performance measurements were executed. V3 should close two evidence seams and then attempt measurement only if the host qualifies.**

## Where we are

The return contains 425 files. Its 424 outer checksum records, 167 source-map files, 166 inner checksum records, complete seven-commit Git history and two patches are independently verified by this packet's offline audit. Shipping Sources/Tests, root/example manifests and locks remain unchanged from accepted V1. Source and command identities bind the final Release benchmark to the successful correctness execution.

| Work | Swift-JSON | Foundation | YYJSON |
|---|---|---|---|
| B1 original Twitter | Eligible | Incompatible roundtrip | Eligible |
| B1 original CITM | Eligible | Eligible | Eligible |
| B1 original Canada | Eligible under explicit finite benchmark policy | Eligible | Incompatible roundtrip |
| B2-S synthetic 1,024-record DTO | Eligible | Eligible | Eligible |
| B2-T local original-Twitter DTO | Eligible | Eligible | Eligible |

That is 13 eligible fixture/peer pairs out of 15. B1 gates compare the complete peer representation/serialization/readmission pipeline; an exclusion is not evidence that the peer parser is wrong. Both typed workloads use the same complete input and model across peers. The real Twitter DTO is explicitly a local projection: 100 statuses and 5,314 audited modeled field visits, not full original JSON field coverage or a verified historical model reproduction.

The three original fixtures have pinned commit, Git blob, length and SHA-256 identities. Six native offline adverse cases reject altered/missing input or provenance before peer decoding/output creation. A separate compiled BenchmarkCore module provides complete observable consumers, and retained optimized call inspections corroborate real constructor/sink calls. Noncryptographic consumption checksums supplement full value/model equality; they do not replace cryptographic input identity.

These checks inspect supplied native evidence. There is no Swift compiler installed in this review environment; native commands were not rerun. Fixture and native binary bytes are omitted from the return, so this review verifies their identities/receipts rather than recomputing omitted bytes.

## The resource-policy result matters

The pinned Canada document hits the default balanced numeric-work ceiling at attempted usage 1,000,001 versus limit 1,000,000. V2 preserves that failure as an executed default-policy control. Its explicit benchmark parser/readmission profile raises only numericWorkUnits to 8,000,000, leaving the other balanced limits and shipping options unchanged.

Accept that transparent finite workload policy. Keep it in every report and rebuilt run identity. Do not call the Canada row default-profile throughput, resource-budget parity or a shipping-engine bug. Do not silently remove accounting, switch to unlimited work, change another quota or relax a peer option to manufacture more eligible rows.

## What has not happened

The 897 schedule rows are planned and contain no durations. They represent 13 pairs times three rounds times three warmups plus 20 samples. There are zero measured warmups/samples, zero medians and zero speed ratios.

The 18 October admission observed load averages 10.72/12.52/12.49 on ten logical CPUs, a competing process over 20% CPU and roughly 550–557 MB free. Refusing measurement was correct under the declared admission policy. Those observations do not establish the host's current state; V3 may make one fresh bounded admission check after its source fixes. Keep the gate rather than reducing thresholds to obtain a chart.

V1's full ASan remains capacity-blocked twice with zero runtime tests; TSan remains dependency/compiler-blocked before adapter tests; both native Linux hosts remain unavailable and CI remains disabled/unexecuted. V2 did not rerun shipping tests, HTTP or the earlier public consumer. Their accepted evidence remains historical and source-bound. No benchmark result can close those gates or approve publication.

## Two concrete V3 priorities

First, explain the two excluded B1 rows with small reproducible mismatch witnesses. Current rows preserve complete expected/observed checksums and counts, but no concrete differing path/value. Emit a bounded deterministic mismatch report for Foundation/Twitter and YYJSON/Canada, preserving scalar-exact member identity and the original/roundtripped values. Reduce a representative case only when the reduced input reproduces the same public pipeline difference. Keep attribution at representation/serializer/readmission unless public evidence proves a narrower stage. Preserve the excluded rows; do not force all 15 to pass.

Second, close the transition from raw measurements to reportable summaries. Current summarize.py accepts a completed measured JSONL with per-group totals and stable checksums, but does not require run_qualified.py's successful host qualification/status or bind to its raw-file hash. It also does not prove the entire expected eligibility matrix and unique per-round/sample identities are present. Duplicate rows balanced by missing rows, an omitted entire group, mixed identities or a host-invalidated file need explicit rejection.

An isolated Python probe reproduced direct-entry acceptance of three synthetic invalid inputs: missing eligibility groups without qualification, duplicate-plus-missing tuples, and mixed run identity. Its report is Evidence/SUMMARY_BOUNDARY_PROBE.json. The synthetic summaries were temporary and discarded; this was a negative validation test, not a performance run or a claim that run_qualified.py produced false results.

This does not invalidate any V2 timing result because none exists. Close the gap before the first performance claim. Retain the useful current full-consumption, no-failed-row and count checks, and strengthen the small validation seam described in MEASUREMENT_EVIDENCE_CONTRACT.md. Ordinary summary formatting and documentation can remain straightforward implementation work.

## Preserved baseline

| Item | Identity |
|---|---|
| V2 HEAD | 583f155c42ae8fa668777ffdde450395efa5f711 |
| V2 tree | b078ba4c6353eecafeadc8d4f9046611be86c9a7 |
| Shipping root lock | 39c1d6ce9303f163552975b79685861f0a95e165967e4413ba6c555e98faa1d6 |
| Benchmark lock | bdb17dd374d3a363247e115a79ec08c2c2057f752f09b7a8959f396ed66a1711 |
| Swift-JSON 1.5.1 | 0dc4e1991e8320edcbc666d4f5bac1b13e181b01 |
| Benchmark-only swift-yyjson 0.6.0 | ecccc733f4817f483f79db348f34237c39a6bcce |
| Vapor 5.0.0-beta.4 | 88754c79b3bb298e2ff2765b092691aae8c757b1 |

Create codex/v3-benchmark-evidence from the return, inspecting later maintainer work without resets. Keep one JSONVapor shipping product, root/example locks, macOS 27, peer options, current model and the scoped finite benchmark profile. V3 changes belong to benchmark qualification and supporting docs/tools. No shipping/API/engine/upstream/toolchain/pin/deployment expansion.

## Execution gates

| Gate | Work | Exit evidence |
|---|---|---|
| G0 | Preserve baseline and inspect capacity | Source/ref/lock/fixture identities; bounded independent-benchmark build plan |
| G1 | Add mismatch witnesses | Both exclusions reproduced at explicit paths, scalar-exact values and bounded minimal controls |
| G2 | Bind measurement to validation | Strict run qualification/raw hash/identity/schedule validation; meaningful adverse tests; no invalid summary publication |
| G3 | Rebuild and requalify | Actual new Release binary, refreshed identities, full correctness/domain/offline-input controls and new schedule |
| G4 | Attempt controlled collection if admitted | One fresh bounded host check, measured/invalidated/not-run status, immutable qualification, raw/summary linkage |
| G5 | Freeze and return | Source/bundle/patch/locks, diagnostics, validation tests, host/run artifacts, continuing gates and disposition |

A harness change invalidates the old binary/run identities. Rebuild the small independent package and refresh the full source/model/options/fixture identity even if direct peers and expected semantics are unchanged. Preserve 13 eligible pairs and both exclusions on the recorded profile unless a changed outcome is explained with a reproducible witness. Do not rebuild the full Vapor graph merely for a benchmark-tool change.

One admitted run normally contains 117 warmup and 780 measured rows under the existing three-round plan. The precomputed schedule, actual rows and validation must agree; planned rows never acquire fabricated durations. Observe host conditions during and after the run, exclude only the owned benchmark process when classifying competing work, retain capacity/runtime bounds and invalidate the whole run if admission conditions cease to hold. Do not stop other projects, wait indefinitely or repeatedly poll for quiet.

If host admission is refused, return CONDITIONAL with completed mismatch/validation/native correctness work and zero timings. If a run fails or is contaminated, retain all raw output as failed/invalidated and publish no comparison summary. GO for V3 needs the strengthened validation, concrete mismatch evidence and an admitted completed run with reproducible summaries. Either disposition preserves open V1 support/safety/release gates.

Return Swift-JSON-Vapor-V3-Return-YYYY-MM-DD.zip with complete source/bundle/cumulative and V3 patches, genuine locks, mismatch witnesses, test-only validation fixtures/results, refreshed input/binary identity, correctness/eligibility, planned and actual row records, admission/during/after evidence, immutable run qualification and raw/summary hashes or explicit not-run status. Keep historical reproduction and NewCodable not established/not-run. No remote writes, CI enablement/dispatch, paid infrastructure, issue/PR, upstream submission or publication.
