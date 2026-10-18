# Swift-JSON-Vapor

**Exact JSON and offline JSON Schema admission for Vapor 5, implemented in native Swift.**

An independently versioned SwiftPM companion to [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON) and [Vapor](https://github.com/vapor/vapor). Use it when exact JSON values, scalar-distinct keys, reusable Draft 2020-12 validation, and explicit resource policies matter. The integration is **opt-in**: it never changes Vapor's default decoder without application configuration.

> **Status: bootstrap / prequalification.** This archive contains a source implementation, tests, reference server, benchmark harness and execution briefs. It has NOT yet been compiled against the real Swift 6.4 + Vapor 5 graph in this environment. Codex G0-G3 must provide native evidence before any release claim. No release is accepted. The qualification agent performed no remote write; externally observed Git ref changes are recorded in the return dossier.

The 2026-10-18 native qualification attempt is **HOLD at G0**: the installed Xcode 27.2 / Swift 6.4 compiler and requested release identities were verified, but the Vapor dependency graph did not resolve within the recorded bounds. The JSON-only reproducer resolved. See the [return dossier](Documentation/Qualification/Return-2026-10-18/RETURN.md) and [minimal reproducers](Reproducers/GraphResolution/README.md). No integration, HTTP, sanitizer or performance pass is claimed.

## Product and pinned baseline

| Component | Pin / policy |
|---|---|
| Swift-JSON | `1.5.1` (exact, released) |
| Vapor | `5.0.0-beta.4` (exact) |
| Swift tools | `6.4+`, strict Swift 6 mode |
| Apple deployment | macOS `27.0`, inherited from pinned Swift-JSON; **not** a proven intrinsic minimum |
| Server targets | macOS and Linux must be individually qualified; WASI is a JSON-core research target, **not** qualified as a Vapor server |
| Runtime package products | One, `JSONVapor`; no C/yyjson/NewCodable dependency |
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

## Native first run

```sh
swift --version                     # Must be 6.4 or later
swift package resolve
swift test -c debug
swift test -c release
swift run -c release --package-path Examples/VaporServer VaporJSONExample
```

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
