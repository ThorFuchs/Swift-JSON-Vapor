# Changelog

All notable changes to this package are listed here. The package follows [Semantic Versioning](https://semver.org); the major version tracks the Vapor major: `1.x` for Vapor 4 (this branch, `vapor4`), `2.x` for Vapor 5 (branch `main`). While Vapor 5 is in beta, `main` releases are `2.0.0-beta.N`, and a new beta may break the API.

## Unreleased

## 1.2.0 (2027-01-02)

### Added

- `JSON` is Vapor `Content`: return it from routes and read it with `req.content.decode(JSON.self)`. `application/json` stays exact, with or without `useJSONVapor()`.
- `JSONVaporSchemaMiddleware` checks the request bodies of a route group against a schema before the route runs.
- `Request.jsonRecords` reads NDJSON and RFC 7464 text sequences record by record, as models or exact values. `JSONVaporStreamResponse` streams any async sequence in the same formats.
- `JSONVaporRequestError` names the record number for streamed bodies.

See [ADR 0004](Documentation/Decisions/0004-json-content-validation-and-streaming.md).

### Changed

- Depends on Swift-JSON `from: "2.1.0"` (was 2.0.0).
- An application with its own `extension JSON: Content` has to remove it.

## 1.1.0 (2026-12-21)

### Changed

- Depends on Swift-JSON `from: "2.0.0"` (was `from: "1.12.1"`). The adapter API is unchanged; code that uses Swift-JSON directly follows the [Swift-JSON 2.0 migration guide](https://github.com/ThorFuchs/Swift-JSON/blob/main/Documentation/Migration/2.0.md). Applications that must stay on Swift-JSON 1.x keep JSON-Vapor 1.0.0.
- Cancellation: Swift-JSON 2.0 reports it as `JSONFailure` with code `.cancelled`. The adapter passes it through unchanged instead of wrapping it in `JSONVaporRequestError`, so a cancelled request never answers 4xx (same as `main`, 2.0.0-beta.2).
- CI runs the tests on Linux only; macOS builds the package and its tests, as on `main`.

## 1.0.0 (2026-12-14)

### Added

- `JSONVapor` for Vapor 4, with the same API as the Vapor 5 line: Swift-JSON as the opt-in `application/json` content coder (`ContentConfiguration.global.useJSONVapor()`), exact JSON request and response helpers (`Request.parseExactJSON`, `JSONVaporResponse`) and offline JSON Schema validation (`JSONVaporSchema`).
- Rejected request bodies answer `400 Bad Request`, or `413 Payload Too Large` for the parser's `inputBytes` limit, through `JSONVaporRequestError`; schema rejections answer `422 Unprocessable Entity` ([ADR 0002](Documentation/Decisions/0002-http-status-for-rejected-bodies.md)).
- Depends on Swift-JSON `from: "1.12.1"` and Vapor `from: "4.122.0"`. Linux (x86_64, arm64) and macOS 15 or later.
- Release lines: `1.x` for Vapor 4 on `vapor4`, `2.x` for Vapor 5 on `main` ([ADR 0003](Documentation/Decisions/0003-release-lines-per-vapor-major.md)).
