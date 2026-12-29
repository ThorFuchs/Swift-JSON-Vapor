<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="Documentation/Identity/dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="Documentation/Identity/light.svg">
    <img alt="Swift JSON Vapor" src="Documentation/Identity/light.png" width="100%">
  </picture>
</h1>

[![CI](https://github.com/ThorFuchs/Swift-JSON-Vapor/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ThorFuchs/Swift-JSON-Vapor/actions/workflows/ci.yml)
[![Documentation](https://github.com/ThorFuchs/Swift-JSON-Vapor/actions/workflows/docs.yml/badge.svg?branch=main)](https://thorfuchs.github.io/Swift-JSON-Vapor/)
[![Vapor 4](https://img.shields.io/github/v/release/ThorFuchs/Swift-JSON-Vapor?sort=semver&filter=1.*&label=Vapor%204)](#versioning)
[![Vapor 5](https://img.shields.io/github/v/release/ThorFuchs/Swift-JSON-Vapor?include_prereleases&sort=semver&filter=2.*&label=Vapor%205)](#versioning)
[![Swift 6.4](https://img.shields.io/badge/Swift-6.4-F05138?logo=swift&logoColor=white)](#requirements)
[![Linux | macOS](https://img.shields.io/badge/platforms-Linux%20%7C%20macOS-555)](#requirements)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

**Exact, strict JSON for [Vapor](https://github.com/vapor/vapor), built on [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON). For Vapor 5 and Vapor 4.**

`JSONVapor` lets a Vapor application use Swift-JSON for `application/json` request and response bodies. Numbers keep every digit, Unicode keys keep their identity, duplicate keys are rejected, every stage has finite limits, and request bodies can be checked against an offline JSON Schema (Draft 2020-12). Rejected bodies get a 400, 413 or 422, never a 500.

You opt in per application, and you can switch back at any time.

[Website](https://thorfuchs.github.io/Swift-JSON-Vapor/) · [Quick start](#quick-start) · [API reference](https://thorfuchs.github.io/Swift-JSON-Vapor/#reference) · [Example server](Examples/VaporServer) · [Changelog](CHANGELOG.md)

> **Which version?** For Vapor 4, use the stable `1.x` line from the [`vapor4` branch](https://github.com/ThorFuchs/Swift-JSON-Vapor/tree/vapor4). This branch is the `2.x` line for Vapor 5 and stays in beta as long as Vapor 5 does.

## Quick start

```swift
// Package.swift
.package(url: "https://github.com/ThorFuchs/Swift-JSON-Vapor.git", from: "1.1.0"),          // Vapor 4
.package(url: "https://github.com/ThorFuchs/Swift-JSON-Vapor.git", from: "2.0.0-beta.3"),   // Vapor 5

// target dependencies
.product(name: "JSONVapor", package: "Swift-JSON-Vapor"),
```

Opt in before the application serves requests:

```swift
import JSONVapor
import Vapor

// Vapor 5: per application
var content = ContentConfiguration.default()
content.useJSONVapor()
let app = try Application(services: .init(contentConfiguration: content))

// Vapor 4: for the whole process
ContentConfiguration.global.useJSONVapor()
```

## Features

### Typed models

Your `Content` models then go through Swift-JSON. Only the `application/json` coder changes; other media types keep Vapor's defaults. The Swift type you decode into decides which values fit: an integer outside the target type's range, a number that overflows `Double` (such as `1e400`) or two keys that collapse into the same Swift `String` are decoding errors. A `Double` or `Float` property gets the nearest binary value, as with any `Codable` decoder; use the exact path below when that is not acceptable.

### Exact values

Routes that must not lose precision can skip `Codable` entirely:

```swift
import JSON
import JSONVapor

app.post("echo") { req async throws in
    let value: JSON = try await req.parseExactJSON()
    return JSONVaporResponse(value)
}
```

`JSON` is also Vapor content, so `req.content.decode(JSON.self)` and returning a `JSON` value from a route work and stay exact.

### JSON Schema validation

Compile the schema once at startup, then validate each request:

```swift
let schema = try JSONVaporSchema(source: #"{"type":"object","required":["id","price"]}"#)

app.post("products") { req async throws in
    let value = try await req.parseExactJSON()
    try schema.requireValid(value)   // throws JSONVaporSchemaError.invalid on a false verdict
    return JSONVaporResponse(value)
}
```

Or check a whole group of routes before they run:

```swift
let products = app.grouped(JSONVaporSchemaMiddleware(schema))
products.post("products") { req in try await req.content.decode(Product.self) }
```

A failed validation is a different error from a resource limit, a syntax error or cancellation, so your host can answer each with the right status code. Schemas are resolved offline; nothing is fetched from the network.

### Streaming

Read NDJSON (or RFC 7464 text sequences) record by record, and stream any async sequence back:

```swift
app.post("events") { req async throws in
    for try await event in req.jsonRecords(as: Event.self) { try await store(event) }
    return HTTPResponse.Status.ok
}

app.get("events") { _ in JSONVaporStreamResponse(allEvents()) }
```

Vapor's body limit applies to each record, and a slow route slows the client down instead of filling memory.

### Errors and status codes

A rejected request body reaches the client as a 4xx answer through Vapor's default `ErrorMiddleware`, as it does with Vapor's default coder:

| Problem | Status |
|---|---|
| Malformed JSON, duplicate keys, invalid UTF-8, a parser limit | 400 Bad Request (`JSONVaporRequestError`) |
| Body larger than the parser's `inputBytes` limit | 413 Content Too Large (`JSONVaporRequestError`) |
| Body does not fit the requested model | 400 Bad Request (`DecodingError`) |
| Body without a JSON content type behind the schema middleware | 415 Unsupported Media Type |
| Body fails the JSON Schema | 422 Unprocessable Content (`JSONVaporSchemaError.invalid`) |

Error reasons never contain the request body or schema details. Need a different policy? Catch `JSONVaporRequestError` and inspect its `failure`, or install your own error middleware.

### Limits

Body collection uses Vapor's own limits. Parsing, model conversion, writing and schema evaluation each have their own finite Swift-JSON limits, configured through `JSONVaporCodec`. These are logical limits, not CPU-time or memory guarantees. Your application still owns authentication and logging; the adapter never logs request bodies.

## Documentation

The [website](https://thorfuchs.github.io/Swift-JSON-Vapor/) has a quick start, requests with their real answers, guides and the API reference for [Vapor 5](https://thorfuchs.github.io/Swift-JSON-Vapor/vapor5/documentation/jsonvapor/) and [Vapor 4](https://thorfuchs.github.io/Swift-JSON-Vapor/vapor4/documentation/jsonvapor/). It documents the latest release of each line. Build it locally with `Scripts/build_site.py`; see [Documentation/Site](Documentation/Site/README.md).

## Example

[`Examples/VaporServer`](Examples/VaporServer) is a small Vapor 5 server with exact, typed and schema-validated routes. Run it from its directory:

```sh
cd Examples/VaporServer
swift run VaporJSONExample          # listens on 127.0.0.1:8080, set JSONVAPOR_PORT to change
curl -X POST -H 'content-type: application/json' \
     --data '{"id":9007199254740993}' localhost:8080/echo
```

## Requirements

| | |
|---|---|
| Swift | 6.4, Swift 6 language mode |
| Linux | Primary platform (x86_64, arm64), tested in CI |
| macOS | 27 or later (Vapor 5's own minimum); 15 or later for Vapor 4. Built in CI |
| Swift-JSON | 2.1.0 or later 2.x |
| Vapor | 5.0.0-beta.6 or later 5.x; 4.122 or later 4.x on `vapor4` |

iOS, tvOS, watchOS and visionOS are out of scope: this is a server package. The adapter enables none of Vapor's optional package traits; your application's own Vapor dependency decides which ones are on.

## Performance

The adapter is about exactness and validation, not speed. [`Benchmarks`](Benchmarks) mirrors Vapor's own content-coder benchmarks, comparing Vapor's default JSON coder with `JSONVaporContentCoder`. In the CI run for `2.0.0-beta.3` on 2026-12-21 (Linux x86_64, Swift 6.4, Swift-JSON 2.0.0, Vapor 5.0.0-beta.7), Vapor's default coder was about 1.4 to 2.4 times faster (median wall clock on a shared runner) and made 1.6 to 3.9 times fewer allocations. Choose this adapter when exact numbers or schema validation matter more than throughput.

## Versioning

The package follows [Semantic Versioning](https://semver.org), and its major version tracks the Vapor major:

| Adapter | Vapor | Branch | Platforms |
|---|---|---|---|
| 2.x | 5 | `main` | Linux, macOS 27+ |
| 1.x | 4 | `vapor4` | Linux, macOS 15+ |

While Vapor 5 is in beta, `main` releases `2.0.0-beta.N`, and a new beta may break the API. `2.0.0` follows Vapor 5.0.0's final release. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## The Swift JSON family

| Package | What it does | Links |
|---|---|---|
| **Swift JSON** | The engine: exact values, strict parsing, JSON Schema, JSON Patch, JSONPath, streaming and a command-line tool | [Site](https://thorfuchs.github.io/Swift-JSON/) · [Source](https://github.com/ThorFuchs/Swift-JSON) |
| **Swift JSON Macros** | `@JSONCodable` models without containers, and JSON and JSONPath literals checked while compiling | [Site](https://thorfuchs.github.io/Swift-JSON-Macros/) · [Source](https://github.com/ThorFuchs/Swift-JSON-Macros) |
| **Swift JSON Vapor** | Exact JSON requests, responses and schema validation for Vapor 5 and Vapor 4 | [Site](https://thorfuchs.github.io/Swift-JSON-Vapor/) · [Source](https://github.com/ThorFuchs/Swift-JSON-Vapor) |
| **Swift JSON Hummingbird** | Exact JSON requests, responses and schema validation for Hummingbird 2 | [Site](https://thorfuchs.github.io/Swift-JSON-Hummingbird/) · [Source](https://github.com/ThorFuchs/Swift-JSON-Hummingbird) |

[Vapor](https://github.com/vapor/vapor) is a separate project; this package is not affiliated with it.

## Contributing

```sh
swift build
swift test
Scripts/build_site.py      # website, examples and DocC; warnings are errors
```

See [CONTRIBUTING.md](CONTRIBUTING.md), the design decisions in [`Documentation/Decisions`](Documentation/Decisions) and [RELEASING.md](RELEASING.md). Questions and help: [SUPPORT.md](SUPPORT.md). Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md). Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md).

The pre-2026-12 qualification records (RC1 dossiers, benchmark tooling, reproducers) were removed from `main`. They remain available at the tag `archive/pre-lean-2026-12`.

## License

Apache-2.0. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
