# Swift-JSON-Vapor

**An opt-in JSON content coder for Vapor 5, built on [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON).**

`JSONVapor` lets a Vapor application use Swift-JSON for `application/json` request and response bodies. It keeps decimal numbers exact, preserves Unicode key identity, rejects duplicate keys and enforces finite parsing and writing limits. It can also validate request bodies against an offline JSON Schema (Draft 2020-12).

It does not replace Vapor's default coder. You opt in per application, and you can switch back at any time.

> **Status:** pre-release. No version has been tagged yet. The adapter builds and its tests pass on Linux x86_64 with Swift 6.4.2, Swift-JSON 1.12.1 and Vapor 5.0.0-beta.6.

## Requirements

| | |
|---|---|
| Swift | 6.4, Swift 6 language mode |
| Linux | Primary platform (x86_64, arm64) |
| macOS | 27 or later (Vapor 5's own minimum) |
| Swift-JSON | 1.12.1 or later 1.x |
| Vapor | 5.0.0-beta.6 or later 5.x |

iOS and other Apple device platforms are out of scope: this is a server package.

## Installation

Until a version is tagged, depend on a branch or a local checkout:

```swift
.package(url: "https://github.com/ThorFuchs/Swift-JSON-Vapor.git", branch: "main"),
```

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

## Limits and host policy

Body collection uses Vapor's own limits. Parsing, model conversion, writing and schema evaluation each have their own finite Swift-JSON limits, configured through `JSONVaporCodec`. These are logical limits, not CPU-time or memory guarantees. Your application still owns authentication, status codes and logging; the adapter never logs request bodies.

## Example

[`Examples/VaporServer`](Examples/VaporServer) is a small Vapor 5 server with exact, typed and schema-validated routes:

```sh
cd Examples/VaporServer
swift run VaporJSONExample          # listens on 127.0.0.1:8080, set JSONVAPOR_PORT to change
curl -X POST -H 'content-type: application/json' \
     --data '{"id":9007199254740993}' localhost:8080/echo
```

## Development

```sh
swift build
swift test
```

See [CONTRIBUTING.md](CONTRIBUTING.md). Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

The pre-2026-12 qualification records (RC1 dossiers, benchmark tooling, reproducers) were removed from `main`. They remain available at the tag `archive/pre-lean-2026-12`.

## License

Apache-2.0. See [LICENSE](LICENSE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
