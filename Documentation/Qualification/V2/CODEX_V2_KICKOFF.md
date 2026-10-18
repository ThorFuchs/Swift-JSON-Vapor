# Codex V2 focused benchmark qualification

Continue the existing repo from V1 bd3434734590616fe59af78b8fca0389fd17418e, tree 2ca68df1f7861e023eaac44fcb1c64bfa7ce6c27. Read the review, BENCHMARK_CONTRACT.md, OPEN_QUALIFICATION_GATES.md, ACCEPTANCE_CASES.json and AGENTS.md first. Prefer a local codex/v2-focused-benchmark branch; preserve current refs and maintainer work.

V1 is accepted as conditional engineering. Its Mac Debug/Release/TCP/tooling and five-file diagnostics passed. ASan stopped twice for capacity, TSan failed at dependency compilation, both native Linux hosts are unavailable and CI jobs are disabled/unexecuted. No sanitizer runtime or Linux tests ran. Preserve these statuses; no unchanged safety retries in this wave.

Keep Swift-JSON 1.5.1, Vapor 5.0.0-beta.4, shipping lock SHA-256 39c1d6ce9303f163552975b79685861f0a95e165967e4413ba6c555e98faa1d6, macOS 27 and one JSONVapor product. Benchmark-only swift-yyjson stays 0.6.0. Do not alter shipping Sources/Tests/manifests/locks or upstream packages. V2 works in Tools/Benchmarks and supporting qualification docs/tools.

1. G0: freeze source/ref identities, inspect real capacity/load and plan only the independent benchmark graph. Use existing portable recorder with explicit package/wave/lane/profile. Respect active disk guard; no full Vapor rebuild or shared-cache cleanup to force progress.
2. G1: resolve/compile real public Swift-JSON/Foundation/YYJSON APIs and generate a genuine separate benchmark lock. Explicitly acquire pinned original fixtures, record size/Git blob/SHA-256 and source/license attribution. Offline run entry rejects missing or modified bytes without network.
3. G2: implement/execute B1 parser-value and B2 typed correctness gates, exact mismatch classifications, synthetic controls and an actual documented twitter model. Match one Swift DTO/options/work boundary across typed peers. Freeze model coverage and historical-reproduction eligibility. Replace the lifetime-only retainResult with observable full result consumption outside the timed region.
4. G3: only after correctness passes, measure Release with frozen inputs and adequate quiet-host/capacity evidence. Rotate deterministic engine order across rounds, retain warmup/raw sample/order/checksum data and declared quantiles. No allocations/CPU/HTTP claims from wall-clock samples. No fetching during runs.
5. G4/G5: audit exclusions and supported interpretation, carry V1 blockers accurately, freeze and return Swift-JSON-Vapor-V2-Return-YYYY-MM-DD.zip with source/bundle/patches/locks, fixtures/models/peer identities, correctness and raw result artifacts, environment/capacity and GO/CONDITIONAL/HOLD.

If the host cannot build safely, return a capacity-blocked implementation with no timings. If correctness passes but the host is not suitable for measurement, return CONDITIONAL with a runnable frozen harness. Do not kill other projects or wait indefinitely. GO needs actual eligible peer/model comparisons and controlled consumed Release samples; it does not close V1 or approve release.

No invented historical reproduction or speed numbers. NewCodable remains not-run. No EngineBench expansion, Collections, streaming, loader, lower deployment, new toolchain/upstream/pin decision, paid infrastructure, remote push/tag/publication, CI enablement/dispatch or issue/PR/outreach.
