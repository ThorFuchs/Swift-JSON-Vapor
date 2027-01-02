# Swift-JSON-Vapor

**An opt-in JSON content coder for Vapor 4, built on [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON).**

`JSONVapor` lets a Vapor application use Swift-JSON for `application/json` request and response bodies. It keeps decimal numbers exact, preserves Unicode key identity, rejects duplicate keys and enforces finite parsing and writing limits. It can also validate request bodies against an offline JSON Schema (Draft 2020-12).

It does not replace Vapor's default coder. You opt in with one line in your configuration, and you can switch back at any time.

[Website](https://thorfuchs.github.io/Swift-JSON-Vapor/) · [API reference for Vapor 4](https://thorfuchs.github.io/Swift-JSON-Vapor/vapor4/documentation/jsonvapor/) · [Example server](Examples/VaporServer) · [Changelog](CHANGELOG.md)

> **Status:** `1.1.0`, the Vapor 4 line (`1.x`, branch `vapor4`). For Vapor 5, use [`main`](https://github.com/ThorFuchs/Swift-JSON-Vapor) (`2.x`). CI tests on Linux (x86_64, arm64) and builds on macOS with Swift 6.4, Swift-JSON 2.1.0 or later 2.x and Vapor 4.122 or later.

## Requirements

| | |
|---|---|
| Swift | 6.4, Swift 6 language mode |
| Linux | Primary platform (x86_64, arm64) |
| macOS | 15 or later (Swift-JSON's minimum) |
| Swift-JSON | 2.1.0 or later 2.x |
| Vapor | 4.122 or later 4.x |

iOS, tvOS, watchOS and visionOS are out of scope: this is a server package.

## Installation

```swift
.package(url: "https://github.com/ThorFuchs/Swift-JSON-Vapor.git", from: "2.0.0-beta.3"),   // Vapor 5
.package(url: "https://github.com/ThorFuchs/Swift-JSON-Vapor.git", from: "1.1.0"),          // Vapor 4
```

Then add the product to your target:

```swift
.product(name: "JSONVapor", package: "Swift-JSON-Vapor"),
```

## Use Swift-JSON for typed Vapor content

```swift
import JSONVapor
import Vapor

// In configure(_:) or before the application serves requests:
ContentConfiguration.global.useJSONVapor()
```

Vapor 4's content coders are process-wide, so this applies to every application in the process. Only the `application/json` coder changes; other media types keep Vapor's defaults. Your `Codable` models then go through Swift-JSON. The Swift type you decode into decides which values fit: an integer outside the target type's range, a number that overflows `Double` (such as `1e400`) or two keys that collapse into the same Swift `String` are decoding errors. A `Double` or `Float` property gets the nearest binary value, as with any `Codable` decoder; use the exact path below when that is not acceptable.

## Work with exact JSON values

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

## Validate against a JSON Schema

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
products.post("products") { req async throws in try req.content.decode(Product.self) }
```

A failed validation is a different error from a resource limit, a syntax error or cancellation, so your host can answer each with the right status code. Schemas are resolved offline; nothing is fetched from the network.

## Stream records

Read NDJSON (or RFC 7464 text sequences) record by record, and stream any async sequence back:

```swift
app.on(.POST, "events", body: .stream) { req async throws in
    for try await event in req.jsonRecords(as: Event.self) { try await store(event) }
    return HTTPStatus.ok
}

app.get("events") { _ async in JSONVaporStreamResponse(allEvents()) }
```

Each record is limited to the application's body limit or to `maxRecordSize`, and a slow route slows the client down instead of filling memory.

## Errors and status codes

A rejected request body reaches the client as a 4xx answer through Vapor's default `ErrorMiddleware`, as it does with Vapor's default coder:

| Problem | Status |
|---|---|
| Malformed JSON, duplicate keys, invalid UTF-8, a parser limit | 400 Bad Request (`JSONVaporRequestError`) |
| Body larger than the parser's `inputBytes` limit | 413 Payload Too Large (`JSONVaporRequestError`) |
| Body does not fit the requested model | 400 Bad Request (`DecodingError`) |
| Body without a JSON content type behind the schema middleware | 415 Unsupported Media Type |
| Body fails the JSON Schema | 422 Unprocessable Entity (`JSONVaporSchemaError.invalid`) |

Error reasons never contain the request body or schema details. Need a different policy? Catch `JSONVaporRequestError` and inspect its `failure`, or install your own error middleware.

## Limits

Body collection uses Vapor's own limits. Parsing, model conversion, writing and schema evaluation each have their own finite Swift-JSON limits, configured through `JSONVaporCodec`. These are logical limits, not CPU-time or memory guarantees. Your application still owns authentication and logging; the adapter never logs request bodies.

## Example

[`Examples/VaporServer`](Examples/VaporServer) is a small Vapor 4 server with exact, typed and schema-validated routes. Run it from its directory:

```sh
cd Examples/VaporServer
swift run VaporJSONExample          # listens on 127.0.0.1:8080, set JSONVAPOR_PORT to change
curl -X POST -H 'content-type: application/json' \
     --data '{"id":9007199254740993}' localhost:8080/echo
```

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

## Development

```sh
swift build
swift test
```

See [CONTRIBUTING.md](CONTRIBUTING.md). Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

The pre-2026-12 qualification records (RC1 dossiers, benchmark tooling, reproducers) were removed from `main`. They remain available at the tag `archive/pre-lean-2026-12`.

## License

Apache-2.0. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
