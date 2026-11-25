# Swift-JSON-Vapor

**Exact JSON values, explicit Codable conversion and reusable offline JSON Schema validation for Vapor 5.**

`JSONVapor` is an opt-in companion to [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON) and [Vapor](https://github.com/vapor/vapor). Use the exact path when rounding a decimal or merging Unicode keys would change a document's meaning. Choose the typed path when your application deliberately wants a Swift `Codable` model.

[Getting started](Documentation/GettingStarted.md) · [Documentation](Documentation/README.md) · [Repository index](INDEX.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## Vapor community contribution

The opt-in codec is being prepared for a reproducible Vapor community contribution, not a replacement of Vapor's default JSON implementation. The [V04 contribution plan](Documentation/Contribution/README.md) tracks compatibility, independent EngineBench evidence, upstream benchmark alignment and release gates. Native results and supported platforms are reported only within their qualified scope.

## Release and qualification status

**RC1 engineering preview: HOLD. Swift-JSON 1.9.0 compatibility is being qualified; no adapter release is approved.** The planned candidate is `0.1.0-rc.1`; it is not an available installation tag. Native API documentation, executable examples and a local static preview passed their scoped checks; public GitHub Pages deployment remains open. See [documentation evidence](Documentation/Release/RC1/NativeDocumentation-2026-10-29/README.md).

The 1.9.0 graph passed 28 tests in both Debug and Release on macOS ARM64 using Swift 6.4.2 and Xcode 27.2. The previous 1.7.0 graph has additional scoped native, public-consumer and TCP evidence on macOS and Linux; those results do not qualify 1.9.0. Consumer and live TCP checks, Linux, ASan and TSan disposition, enabled CI, and public documentation publication remain release work. Linux ARM64 is deferred; benchmarks are separate and carry no performance claim.

See the [current RC1 assessment](Documentation/Release/RC1/CURRENT_QUALIFICATION.md), [lean workflow](Docs/ADR/0001-lean-process.md), and [1.9.0 baseline decision](Docs/ADR/0002-swift-json-1.9.0.md). Historical results retain their original dependency and tool identities.

## Requirements and package boundary

| Component | Exact baseline |
|---|---|
| Swift-JSON | Released `1.9.0` |
| Vapor | `5.0.0-beta.4` |
| Swift | Tools manifest 6.4; strict Swift 6 language mode |
| Qualified Mac tool roles | Swift 6.4 release package manager; Xcode 27.2 Apple Swift 6.4.2 compiler and SDK 27.2 |
| Apple deployment | macOS 27; lower deployment is unqualified |
| Shipping product | One library, `JSONVapor`, with two direct upstream packages |

YYJSON and other benchmark work stay in `Tools/Benchmarks`. No compatibility with every Vapor 5 release, lower Apple deployment or WASI HTTP hosting is implied. [Platform boundaries](Documentation/Architecture/PLATFORMS.md) and [release scope](Documentation/Release/RC1/SPEC_DRAFT.md) explain the limits.

## Install from a local checkout

Until a public adapter release is approved, use a sibling checkout. These are manifest fragments; the [complete public-consumer manifest](Examples/PublicConsumer/Package.swift) supplies an executable package.

```swift
.package(path: "../Swift-JSON-Vapor"),
.package(url: "https://github.com/ThorFuchs/Swift-JSON.git", exact: "1.9.0"),
.package(url: "https://github.com/vapor/vapor.git", exact: "5.0.0-beta.4"),
```

Declare the products your target imports:

```swift
.product(name: "JSONVapor", package: "Swift-JSON-Vapor"),
.product(name: "JSON", package: "Swift-JSON"),
.product(name: "Vapor", package: "vapor"),
```

Keep each package's genuine `Package.resolved`. An independent consumer resolves its own graph. A released URL/tag installation example will be added only when that tag actually exists and has passed public consumption.

## Exact values and offline validation

```swift
import Foundation
import JSON
import JSONVapor

let codec = JSONVaporCodec()
let value = try codec.parse(Data(#"{"id":9007199254740993,"price":0.1,"é":1,"e\u0301":2}"#.utf8))
let bytes = try codec.serialize(value)

let schema = try JSONVaporSchema(source: #"{"type":"object","required":["id","price"]}"#)
try schema.requireValid(value)
```

The direct path preserves exact decimal mathematics and decoded Unicode scalar key identity. It rejects duplicate decoded keys, malformed UTF-8 and trailing documents. Serialization may normalize number spelling and whitespace; preserve original bytes separately when source-byte identity matters.

Compile schemas at application startup and reuse the immutable plan. A completed false verdict is different from a thrown compilation, evaluation, resource or cancellation error. Schema resources are offline; no implicit network lookup is performed. [Schema and failure guide](Sources/JSONVapor/Documentation.docc/OfflineSchemaAndFailures.md).

## Opt in to typed Vapor content

```swift
import JSONVapor
import Vapor

var content = ContentConfiguration.default()
content.useJSONVapor(JSONVaporContentCoder())
let services = Application.ServiceConfiguration(contentConfiguration: content)
let app = try Application(services: services)
```

Configure content before creating the application. Only `application/json` registration changes. The requested Swift model controls numeric and key narrowing; this path is not a universal lossless replacement for exact JSON. Date/Data policies and per-call `userInfo` are explicit. [Typed content and context](Sources/JSONVapor/Documentation.docc/TypedContentAndContext.md).

For exact HTTP values, use `Request.parseExactJSON(using:)` and return `JSONVaporResponse`. They bypass typed model conversion. The [standalone demo](Examples/VaporServer/README.md) shows route registration, startup and actual localhost TCP qualification.

## Resource and host policy

Transport collection, parsing, model conversion, writing and schema evaluation have separate limits. There is no single combined CPU/RSS/time budget. The host chooses authentication, transport limits, status codes and safe logging; avoid blanket translation of every failure into a client error.

The demo's observed HTTP/1.1 cancellation outcome is an empty 500 with connection close, followed by healthy recovery. It does not publish successful JSON after observed cancellation. This is not a promise that every cancellation returns 503 or that every client disconnect cancels owned work. [Resources and cancellation](Sources/JSONVapor/Documentation.docc/ResourcesAndCancellation.md).

## Development and support

Start with [CONTRIBUTING.md](CONTRIBUTING.md) for source checks and native reproduction. The [documentation hub](Documentation/README.md) separates public guides, current qualification and historical engineering records. GitHub Issues will handle ordinary bugs/support once the repository is public; [SUPPORT.md](SUPPORT.md) explains availability and scope. Sensitive vulnerability reports belong in the private route in [SECURITY.md](SECURITY.md).

Content Collections, streaming, external schema-loading APIs and NewCodable integration are outside RC1. Controlled peer timings remain a separate evidence track; no historical Vapor issue timing is presented as this repository's result.

Original code is Apache-2.0. See [LICENSE](LICENSE), [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and [CHANGELOG.md](CHANGELOG.md).
