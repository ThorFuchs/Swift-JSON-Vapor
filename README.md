# Swift-JSON-Vapor

**An opt-in JSON content coder for Vapor 5, built on [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON).**

`JSONVapor` lets a Vapor application use Swift-JSON for `application/json` request and response bodies. It keeps decimal numbers exact, preserves Unicode key identity, rejects duplicate keys and enforces finite parsing and writing limits. It can also validate request bodies against an offline JSON Schema (Draft 2020-12).

It does not replace Vapor's default coder. You opt in per application, and you can switch back at any time.

> **Status:** pre-release, tracking Vapor 5's beta. No version has been tagged yet; the first release will be `2.0.0-beta.1`. For Vapor 4, see the [`vapor4` branch](https://github.com/ThorFuchs/Swift-JSON-Vapor/tree/vapor4) (`1.x`). CI builds and tests on Linux (x86_64, arm64) and macOS with Swift 6.4, Swift-JSON 1.12.1 or later and Vapor 5.0.0-beta.6.

## Requirements

| | |
|---|---|
| Swift | 6.4, Swift 6 language mode |
| Linux | Primary platform (x86_64, arm64) |
| macOS | 27 or later (Vapor 5's own minimum) |
| Swift-JSON | 1.12.1 or later 1.x |
| Vapor | 5.0.0-beta.6 or later 5.x |

iOS, tvOS, watchOS and visionOS are out of scope: this is a server package. The adapter enables none of Vapor's optional package traits; your application's own Vapor dependency decides which ones are on.

## Installation

Until `2.0.0-beta.1` is tagged, depend on the `main` branch:

```swift
.package(url: "https://github.com/ThorFuchs/Swift-JSON-Vapor.git", branch: "main"),
```

After the first release:

```swift
.package(url: "https://github.com/ThorFuchs/Swift-JSON-Vapor.git", from: "2.0.0-beta.1"),   // Vapor 5
.package(url: "https://github.com/ThorFuchs/Swift-JSON-Vapor.git", from: "1.0.0"),          // Vapor 4
```

Then add the product to your target:

```swift
.product(name: "JSONVapor", package: "Swift-JSON-Vapor"),
```

## Use Swift-JSON for typed Vapor content

```swift
import JSONVapor
import Vapor

var content = ContentConfiguration.default()
content.useJSONVapor()
let app = try Application(services: .init(contentConfiguration: content))
```

Configure content before creating the application. Only the `application/json` coder changes; other media types keep Vapor's defaults. Your `Codable` models then go through Swift-JSON. The Swift type you decode into decides which values fit: an integer outside the target type's range, a number that overflows `Double` (such as `1e400`) or two keys that collapse into the same Swift `String` are decoding errors. A `Double` or `Float` property gets the nearest binary value, as with any `Codable` decoder; use the exact path below when that is not acceptable.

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

A failed validation is a different error from a resource limit, a syntax error or cancellation, so your host can answer each with the right status code. Schemas are resolved offline; nothing is fetched from the network.

## Errors and status codes

A rejected request body reaches the client as a 4xx answer through Vapor's default `ErrorMiddleware`, as it does with Vapor's default coder:

| Problem | Status |
|---|---|
| Malformed JSON, duplicate keys, invalid UTF-8, a parser limit | 400 Bad Request (`JSONVaporRequestError`) |
| Body larger than the parser's `inputBytes` limit | 413 Content Too Large (`JSONVaporRequestError`) |
| Body does not fit the requested model | 400 Bad Request (`DecodingError`) |
| Body fails the JSON Schema | 422 Unprocessable Content (`JSONVaporSchemaError.invalid`) |

Error reasons never contain the request body or schema details. Need a different policy? Catch `JSONVaporRequestError` and inspect its `failure`, or install your own error middleware.

## Limits

Body collection uses Vapor's own limits. Parsing, model conversion, writing and schema evaluation each have their own finite Swift-JSON limits, configured through `JSONVaporCodec`. These are logical limits, not CPU-time or memory guarantees. Your application still owns authentication and logging; the adapter never logs request bodies.

## Example

[`Examples/VaporServer`](Examples/VaporServer) is a small Vapor 5 server with exact, typed and schema-validated routes. Run it from its directory:

```sh
cd Examples/VaporServer
swift run VaporJSONExample          # listens on 127.0.0.1:8080, set JSONVAPOR_PORT to change
curl -X POST -H 'content-type: application/json' \
     --data '{"id":9007199254740993}' localhost:8080/echo
```

## Performance

The adapter is about exactness and validation, not speed. [`Benchmarks`](Benchmarks) mirrors Vapor's own content-coder benchmarks, comparing Vapor's default JSON coder with `JSONVaporContentCoder`. On a local Linux run in December 2026, Vapor's default coder was about 8 to 30 times faster and made 2.5 to 12 times fewer allocations. Choose this adapter when exact numbers or schema validation matter more than throughput.

## Versioning

The package follows [Semantic Versioning](https://semver.org), and its major version tracks the Vapor major:

| Adapter | Vapor | Branch | Platforms |
|---|---|---|---|
| 2.x | 5 | `main` | Linux, macOS 27+ |
| 1.x | 4 | `vapor4` | Linux, macOS 15+ |

While Vapor 5 is in beta, `main` releases `2.0.0-beta.N`, and a new beta may break the API. `2.0.0` follows Vapor 5.0.0's final release. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Development

```sh
swift build
swift test
```

See [CONTRIBUTING.md](CONTRIBUTING.md). Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

The pre-2026-12 qualification records (RC1 dossiers, benchmark tooling, reproducers) were removed from `main`. They remain available at the tag `archive/pre-lean-2026-12`.

## License

Apache-2.0. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
