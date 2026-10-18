# Independent correctness-gated benchmark

This development-only package pins Swift-JSON 1.5.1 and swift-yyjson 0.6.0; Foundation comes from the selected native SDK. It never enters JSONVapor's shipping graph. V2 qualification and disposition are in `Documentation/Qualification/V2` at repository root. No timing is a result until correctness, frozen inputs, Release identity and quiet-host admission all pass.

Explicit network preparation, from repository root:

```sh
python3 Tools/Benchmarks/Scripts/fetch_fixtures.py
python3 Tools/Benchmarks/Scripts/model_coverage.py
python3 Scripts/qualify.py --wave V2 --label bench-resolve --lane bench-release --configuration release --package Tools/Benchmarks -- swift package resolve
python3 Scripts/qualify.py --wave V2 --label bench-build --lane bench-release --package Tools/Benchmarks --timeout 600 --disk-floor-bytes 500000000 --verbose -- swift build -c release -j 1 -Xswiftc -j1 --disable-index-store --force-resolved-versions
python3 Scripts/qualify.py --wave V2 --label bench-bin --lane bench-release --package Tools/Benchmarks -- swift build -c release --show-bin-path --force-resolved-versions
python3 Scripts/discover_executable.py --query-receipt .qualification/V2/bench-bin.json --build-receipt .qualification/V2/bench-build.json --product JSONVaporBench --output .qualification/V2/bench-binary.json
python3 Tools/Benchmarks/Scripts/prepare_run.py --build-receipt .qualification/V2/bench-build.json --discovery .qualification/V2/bench-binary.json --output .qualification/V2/RUN_INPUTS.json
```

Use fresh labels/output paths and the accepted explicit four-role Mac profile. Native data hashing uses the selected SDK's CryptoKit; a host lacking it fails explicitly as unqualified, not silently switching a hashing implementation. Linux is unqualified and unavailable in this wave. No toolchain or dependency upgrade is part of reproduction.

Read the actual absolute `binary` from RUN_INPUTS.json. Invoke it directly with `--mode correctness --root /absolute/Tools/Benchmarks --fixtures /absolute/Tools/Benchmarks/Fixtures --identity /absolute/RUN_INPUTS.json --output /absolute/correctness.jsonl`. The executable itself verifies source/model/options/lock/binary identity and all three fixture lengths, pinned Git blob SHA-1, SHA-256 and provenance before decoding and at completion. There is no fetch in execution. `adverse_inputs.py --identity PATH --output NEW_DIRECTORY` runs missing/truncated/tampered/wrong-provenance checks under Mac OS network denial.

B1 is same-bytes parser-plus-value construction. Complete public peer serialization, exact public reparse/equality and scalar-exact traversal happen outside timing. A mismatch is classified at the representation/serialization roundtrip boundary, not attributed automatically to the parser. Incompatible/unsupported rows are retained and excluded from comparisons. Native exactness is not silently projected through Foundation dictionaries.

B2-S is deterministic synthetic bytes to the same BenchEnvelope. B2-T is the original Twitter input to the same documented local TwitterResponse; see MODEL.md and the exhaustive property/type/ignored-field audit in MODEL_COVERAGE.json. Historical reproduction is not established. NewCodable remains not-run. No historical performance table is copied into local results.

A separately compiled BenchmarkCore module exposes non-inlinable constructors and sinks. Every admitted result is fully consumed into a checked FNV-1a-64 checksum, type/count framing, scalar UTF8 and normalized exact decimals. Objects sort by scalar UTF8; arrays retain order; zero has mathematical identity. Typed consumption visits every stored field via one common model encoder. Fixture/source SHA-256 is cryptographic identity; this checksum is a noncryptographic consumption witness plus full semantic/DTO equality. Retained optimized symbols/call sites establish the opaque boundary beyond annotations alone. Full out-of-interval traversal/serialization affects caches/thermal state and is disclosed.

`--mode schedule` emits deterministic plans without duration fields; it is not executed measurement. The default measured schedule is three rounds, three warmups and 20 samples per eligible peer per round, rotating starting peer by round+sample. `run_qualified.py --identity PATH --output NEW_DIRECTORY` observes bounded host admission, runs only if admitted, samples load throughout and checks host state afterward. A busy host yields STATUS.json `not-run` and zero raw timings. No processes are stopped and there is no quiet-wait loop. Invalidated/failed raw rows remain retained, never trimmed to successes.

Only valid completed measured raw JSONL is accepted by summarize.py. Quantiles use nearest rank `sorted[ceil(p*n)-1]`, with p50, p90, quartiles, min/max and zero removed outliers. Values are elapsed DispatchTime wall nanoseconds, never CPU time, allocations, instructions or HTTP throughput. Schema, HTTP and profiler lanes remain not-run. OPTIONS.json fixes all boundaries and defaults.

Fixture source is nativejson-benchmark commit 478d5727c2a4048e835a29c65adecc7d795360d5. IDENTITIES.json pins exact sizes/Git blobs/SHA-256; VERIFIED.json is preparation evidence, revalidated against compiled immutable expectations. Source repository license is MIT (Milo Yip, 2014); original data attribution and license evidence are retained in the return. Large fixture bytes are deliberately excluded from the ZIP pending separate redistribution review. The exact acquisition recipe and hashes reproduce them.

The Canada fixture exceeds the released engine’s balanced `numericWorkUnits` ceiling (1,000,001 attempted against 1,000,000). Every run retains that default-policy witness. Benchmark parsing and exact readmission explicitly set only this finite quota to 8,000,000; all other balanced limits remain. `OPTIONS.json` freezes this local workload decision; shipping defaults are unchanged.
