# Swift-JSON-Vapor

**Exact JSON and offline JSON Schema admission for Vapor 5, implemented in native Swift.**

An independently versioned SwiftPM companion to [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON) and [Vapor](https://github.com/vapor/vapor). Use it when exact JSON values, scalar-distinct keys, reusable Draft 2020-12 validation, and explicit resource policies matter. The integration is **opt-in**: it never changes Vapor's default decoder without application configuration.

> **Current RC1: CONDITIONAL; release not approved.** [Swift-JSON 1.7.0 rebaseline](Documentation/Release/RC1/SWIFT_JSON_HANDSHAKE.md) now passes fresh Mac ARM64 Debug/Release (28 functions / 36 invocations each), scoped adapter diagnostics and all 60 real TCP witnesses with a strict JSON oracle. The independent consumer resolves its own genuine lock but its build is capacity-blocked; Tools Release also hit the disk floor before refreshed correctness. Safety/Linux/CI gates remain open and timings remain not-run. [Release approval workflow prepared](Documentation/Release/RC1/RELEASE_APPROVAL_WORKFLOW.md). Historical V1–V3 results below retain their original 1.5.1 inputs.

> **Historical V1 status: CONDITIONAL; release not approved.** Fresh macOS 27 ARM64 Debug and Release each pass 28 test functions (36 parameterized invocations), and a rebuilt separate demo passes all 60 live TCP witnesses, including 16 concurrent successes plus independent failure. Supported warnings/strict-memory diagnostics pass for all five adapter Swift files. Two full ASan attempts are capacity-blocked; TSan is compiler-blocked before tests; native Linux hosts are unavailable. CI preparation is local and disabled. The accepted V0.5 public consumer evidence is preserved, not counted as a fresh V1 run. See the [V1 return](Documentation/Qualification/V1/RETURN.md) for exact scope, receipts and disposition.

The [audited V0 HOLD](Documentation/Qualification/Return-2026-10-18/RETURN.md) remains historical evidence: it had zero executed adapter tests and no root lock. V0.5 recovered the graph without changing either upstream pin or deployment. V1 preserves that accepted baseline and adds portable qualification tooling, fresh Mac regression/TCP evidence and separate safety lanes. See the [V1 return](Documentation/Qualification/V1/RETURN.md) and [platform matrix](Documentation/Qualification/V1/PLATFORM_MATRIX.md) for executed results and unavailable lanes. Native Linux hosts are unavailable; CI preparation is local and disabled. V2 now has a native correctness-qualified independent benchmark harness: 13 eligible work/peer pairs, six offline adverse cases, and zero timing rows because the host failed load/capacity admission. See the [V2 CONDITIONAL return](Documentation/Qualification/V2/RETURN.md). V3 adds concrete mismatch reproducers and 41 test-only evidence-validation cases, with a rebuilt correctness pass and a single refused admission attempt: zero native timing rows. See the [V3 CONDITIONAL return](Documentation/Qualification/V3/RETURN.md). V1 safety/Linux/CI gates remain unchanged. No remote writes were performed.

## Product and pinned baseline

| Component | Pin / policy |
|---|---|
| Swift-JSON | `1.7.0` (exact, released; owner-approved RC1 baseline, qualification scope above) |
| Vapor | `5.0.0-beta.4` (exact) |
| Swift tools | `6.4` manifest; Mac qualification uses 6.4 release PM / Xcode 27.2 Swift 6.4.2 compiler, strict Swift 6 mode |
| Apple deployment | macOS `27.0`, inherited from pinned Swift-JSON; **not** a proven intrinsic minimum |
| Server targets | macOS and Linux must be individually qualified; WASI is a JSON-core research target, **not** qualified as a Vapor server |
| Runtime package products | One, `JSONVapor`; YYJSON and NewCodable absent from shipping reachability. Vapor's transitive graph includes C support targets; native Swift describes the JSON engine and adapter |
| License | Apache-2.0 original work; upstream dependencies remain under their own licenses |

## Four focused APIs

**Exact bytes to JSON:**

```swift
import JSON
import JSONVapor

let codec = JSONVaporCodec()
let exact = try codec.parse(Data(#"{"id":9007199254740993,"price":0.1}"#.utf8))
let outputBytes = try codec.serialize(exact)
```

**Exact HTTP response:**

```swift
app.get("exact") { _ async throws -> JSONVaporResponse in
    JSONVaporResponse(try codec.parse(Data(#"{"n":9007199254740993}"#.utf8)), codec: codec)
}
```

**Opt-in typed Vapor content coder:**

```swift
var content = ContentConfiguration.default()
content.useJSONVapor(JSONVaporContentCoder(codec: codec))
let services = Application.ServiceConfiguration(contentConfiguration: content)
let app = try Application(services: services)
```

**Offline reusable schema:**

```swift
let schema = try JSONVaporSchema(source: #"{"type":"integer","minimum":0}"#)
let value = try codec.parse(Data("42".utf8))
try schema.requireValid(value)
```

`JSONVaporCodec` deliberately exposes **two different semantics**: exact JSON values (no model conversion) and explicit `Codable` model projections (requested Swift types determine representable values). Dates default to an explicit ISO-8601 policy, which is not guaranteed byte-for-byte identical to Vapor's existing formatter. Configure that policy deliberately.

## Repository structure

```text
Swift-JSON-Vapor/
├── Package.swift                     # Shipping product, no benchmark peers
├── Sources/JSONVapor/               # Codec, ContentConfiguration, response, request, schema
├── Tests/JSONVaporTests/            # Source, typed, schema and Vapor HTTP witnesses
├── Examples/VaporServer/            # Executable Vapor 5 example, separate package
├── Tools/Benchmarks/               # Separate SwiftPM peer benchmark, NOT runtime dependency
├── Documentation/Architecture/      # Dependency/platform/value/failure boundaries
├── Documentation/Decisions/         # Recorded ADRs and release policies
├── Documentation/Qualification/     # Acceptance, evidence, matrix
├── Documentation/Performance/       # Correctness-gated benchmark methodology
├── Documentation/Community/         # Maintainer engagement and upstream non-goals
├── Scripts/                          # Safe bootstrap checks
├── AGENTS.md                         # Codex repository execution rules
└── CODEX_KICKOFF.md                  # Gated implementation and return contract
```

## Native reproduction

```sh
python3 Scripts/qualify.py --wave RC1 --profile Documentation/Release/RC1/MACOS_PROFILE.json --label local-resolve --lane local-debug -- swift package resolve
python3 Scripts/qualify.py --wave RC1 --profile Documentation/Release/RC1/MACOS_PROFILE.json --label local-debug --lane local-debug --timeout 1800 --disk-floor-bytes 1500000000 -- swift test -c debug -j 2 -Xswiftc -j2 -Xswiftc -gnone -Xcc -g0 --disable-index-store --force-resolved-versions
python3 Scripts/qualify.py --wave RC1 --profile Documentation/Release/RC1/MACOS_PROFILE.json --label local-release --lane local-release --configuration release --timeout 1800 --disk-floor-bytes 1500000000 -- swift test -c release -j 2 -Xswiftc -j2 -Xswiftc -gnone -Xcc -g0 --disable-index-store --force-resolved-versions
```

The recorder selects the four absolute roles in [the approved RC1 Mac profile](Documentation/Release/RC1/MACOS_PROFILE.json), including `SWIFT_EXEC` and `SWIFTPM_CUSTOM_LIBS_DIR`, and preserves per-command evidence. Adapt that explicit profile to installed tools on another host; do not substitute a sibling lock or silently switch versions. Use fresh labels and separate lanes for package, configuration and sanitizer. Select `--profile`, `--wave`, `--evidence-dir` and `--artifacts-dir` explicitly on another host; the Linux profile requires native absolute tools and removes Apple overrides. The [V1 reproduction guide](Documentation/Qualification/V1/REPRODUCING.md) covers discovery and HTTP. Commands serialize within a wave; caches and host load are recorded, so this is no clean-cache performance claim. See the [demo instructions](Examples/VaporServer/README.md) and [public consumer](Examples/PublicConsumer/README.md).

Host middleware owns public status and logging policy. The demo returns bounded syntax 400, client input/body 413, semantic schema 422 and distinct operational errors. Cancellation is terminal: the tested HTTP/1.1 server emitted its empty 500/connection-close fallback after cancellation, while in-memory policy can return 503. No successful JSON payload was published. See [ERROR_POLICY.md](Documentation/Qualification/V0_5/ERROR_POLICY.md).

The separate benchmark is described in [Tools/Benchmarks/README.md](Tools/Benchmarks/README.md). It prepares the original `twitter`, `citm_catalog`, and `canada` inputs from a pinned upstream commit. **No performance results have yet been produced by this bootstrap.** NewCodable is a separately qualified future lane, never assigned the Vapor maintainer's historical timings.

## What the package is not

It is not a replacement for Vapor's default JSON behavior, not a new JSON engine, not an ORM, not a JSON Content Collections framework, not a streaming HTTP implementation, and not a claim that a 64-bit platform guarantee implies Android or WASI compatibility. We are deliberately building the smallest useful integration first, then qualifying errors, performance and real users before widening the API.

## Development rules

- Preserve source fidelity; do not route exact JSON through `[String: Any]`, `JSONSerialization`, or unqualified `Double`.
- Do not label a partial/failed schema evaluation `invalid`: operational errors throw.
- Do not leak raw request documents, diagnostics or secrets to HTTP errors/logs.
- Allow hosts to choose status codes, limit profiles, date policies and safe error bodies.
- Honor Vapor request body limits **and** Swift-JSON's finite operation limits; current separate meters are *not* a single cumulative end-to-end budget.
- Separate parser/DOM, typed Codable, schema and HTTP benchmark claims.
- No remote publish, push, tag, upstream PR or default decoder replacement without maintainer approval.

[Codex kickoff](CODEX_KICKOFF.md) · [Design](Documentation/Architecture/OVERVIEW.md) · [Acceptance](Documentation/Qualification/ACCEPTANCE.md) · [Benchmarking](Documentation/Performance/BENCHMARK_SPEC.md)
