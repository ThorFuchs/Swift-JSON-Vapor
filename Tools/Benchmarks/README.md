# Focused peer benchmarks — reproducible, correctness-gated

This is a **small development-only companion package**. It does not become a runtime dependency of JSONVapor and does not replace the user's separate EngineBench laboratory.

## Original peer discussion

Vapor issue [#3598](https://github.com/vapor/vapor/issues/3598) reports results for `twitter`, `citm_catalog` and `canada` on Apple M6 and an AMD EPYC/Linux host. Our benchmark uses the **identical fixture names and verified upstream byte objects** but cannot replicate the original CPU, version, measurement tools or microarchitectural noise. Comparisons are made only among engines actually run on the *same* host, in the *same* lane.

## Preparation (explicit network step)

```sh
python3 Tools/Benchmarks/Scripts/fetch_fixtures.py
swift run -c release --package-path Tools/Benchmarks JSONVaporBench \
  Tools/Benchmarks/Fixtures 30 > results.jsonl
```

The downloader uses pinned nativejson-benchmark commit `478d5727c2a4048e835a29c65adecc7d795360d5`, verifies Git blob SHA-1 and length **before writing**, and records fresh SHA-256 hashes in `Fixtures/VERIFIED.json`. It does not redistribute original fixture bytes in this bootstrap. SHA-1 here is Git's upstream object identity, not a modern security guarantee; SHA-256 is materialized upon download. Vendor/redistribution rules need review before including these fixtures in a release.

## Current lanes

* **DOM**: strict native JSONParser, Foundation JSONSerialization and YYJSONValue, all over the same input bytes. The peer's JSON roundtrip must equal the native exact value, or the lane is explicitly marked *incompatible* without timing comparisons. DOMs have different layouts; this is an application-level parse-to-value comparison, not isolated SIMD lexer throughput.
* **Codable-decode**: deterministic synthetic typed `BenchEnvelope`; Swift-JSON's parser+native value decoder, Foundation JSONDecoder and YYJSONDecoder. One exact typed model is decoded and all values are compared before timing.
* **NewJSONDecoder**: **not run**. The original Vapor maintainer used an experimental toolchain/prototype. A later milestone must pin its source/API and add a separately compiled compatible consumer; its number must not be fabricated or silently transplanted.
* **HTTP**: pending a future end-to-end harness; do not call these microbenchmarks Vapor HTTP results.

Rows are JSONL, with `status`, `samples`, `p50Nanoseconds`, `p90Nanoseconds`, `mode`, `fixture` and `engine`. There are **no published result numbers** in this repository. Note Swift-JSON's exactness, strict duplicate-key policy, and resource admission create genuine semantic differences; incompatible peers are not forced into misleading equivalence. All benchmarking should be rerun after pin updates.

## Measurement contract

Run Swift 6.4 in Release on an idle controlled machine. Record OS, arch, compiler, SDK, compiler flags, hardware, thermal/power state, fixture SHA-256, toolchain and package resolutions, baseline/no-op costs, and per-engine allocations/instructions with platform profilers in a subsequent qualification. The current simple `DispatchTime` timing measures wall-clock elapsed time and has no CPU instruction or allocation counter. Reject samples under severe jitter. Use matched inputs and disclose memory ownership differences. Keep parse-only, typed Codable, schema-validation and HTTP paths **separate**. No performance ranking or speedup claim is authorized until audited runs exist.
