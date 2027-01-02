# Changelog

All notable changes to this package are listed here. The package follows [Semantic Versioning](https://semver.org); the major version tracks the Vapor major: `2.x` for Vapor 5 (this branch, `main`), `1.x` for Vapor 4 (branch `vapor4`). While Vapor 5 is in beta, `main` releases are `2.0.0-beta.N`, and a new beta may break the API.

## Unreleased

## 2.0.0-beta.4 (2027-01-02)

### Added

- `JSON` is Vapor `Content`: return it from routes and read it with `req.content.decode(JSON.self)`. `application/json` stays exact, with or without `useJSONVapor()`.
- `JSONVaporSchemaMiddleware` checks the request bodies of a route group against a schema before the route runs.
- `Request.jsonRecords` reads NDJSON and RFC 7464 text sequences record by record, as models or exact values. `JSONVaporStreamResponse` streams any async sequence in the same formats.
- `JSONVaporRequestError` names the record number for streamed bodies.

See [ADR 0004](Documentation/Decisions/0004-json-content-validation-and-streaming.md).

### Changed

- Depend on Swift-JSON `from: "2.1.0"` (was 2.0.0).
- An application with its own `extension JSON: Content` has to remove it.

### Documentation

- Documentation website with a quick start, checked examples and guides, in the design of the Swift JSON site. It documents the latest release and moves to a new one by itself.
- The reference covers Vapor 5 and Vapor 4 side by side.
- Issue forms, support, release and conduct documents.
- README: performance figures measured with Swift-JSON 2.0.0. The old ones predate it.

## 2.0.0-beta.3 (2026-12-21)

### Changed

- Depend on the final Swift-JSON 2.0.0 (`from: "2.0.0"`, was `from: "2.0.0-beta.1"`). No API change. Vapor stays `from: "5.0.0-beta.6"`; tested with 5.0.0-beta.7.

## 2.0.0-beta.2 (2026-12-20)

### Changed

- Depend on Swift-JSON `from: "2.0.0-beta.1"` (was 1.12.1). The adapter's own API is unchanged; Swift-JSON types it exposes follow the [Swift-JSON 2.0 migration guide](https://github.com/ThorFuchs/Swift-JSON/blob/main/Documentation/Migration/2.0.md).
- Cancellation arrives as `JSONFailure.cancelled` (Swift-JSON 2.0) instead of `CancellationError`. `parseExactJSON` and the content decoder pass it through instead of wrapping it in `JSONVaporRequestError`, so a cancelled task never answers 4xx.
- Numbers are written in plain decimal notation (`19.99`, `100`), as Swift-JSON 2.0 does.
- CI: benchmarks gate on malloc counts only; an improvement no longer fails the job.

## 2.0.0-beta.1 (2026-12-14)

### Added

- `JSONVapor` library: Swift-JSON as Vapor 5's opt-in `application/json` content coder (`ContentConfiguration.useJSONVapor()`), exact JSON request and response helpers (`Request.parseExactJSON`, `JSONVaporResponse`) and offline JSON Schema validation (`JSONVaporSchema`).
- `JSONVaporRequestError`: rejected request bodies answer `400 Bad Request`, or `413 Content Too Large` for the parser's `inputBytes` limit, instead of `500`. See [ADR 0002](Documentation/Decisions/0002-http-status-for-rejected-bodies.md).
- `JSONVaporSchemaError` conforms to `AbortError` and answers `422 Unprocessable Content`.

### Changed

- `parseExactJSON` and the content decoder throw `JSONVaporRequestError` (with the original `JSONFailure` in `failure`) instead of a bare `JSONFailure`.
- The adapter enables none of Vapor's optional package traits.
- Depend on Swift-JSON `from: "1.12.1"` and Vapor `from: "5.0.0-beta.6"` instead of exact pins. `Package.resolved` is no longer committed.
- Linux (x86_64, arm64) is the primary platform; macOS 27 or later is supported. CI tests on GitHub-hosted Linux runners and builds on macOS.
- Benchmarks mirror Vapor's content-coder benchmarks for `JSONVaporContentCoder` (`Benchmarks/`, Linux CI job).
- The example server is a small application using Vapor's default error handling.
- Release lines: `2.x` for Vapor 5 on `main`, `1.x` for Vapor 4 on `vapor4` ([ADR 0003](Documentation/Decisions/0003-release-lines-per-vapor-major.md)).

### Removed

- RC1 qualification records, benchmark tooling and reproducers. They remain at the tag `archive/pre-lean-2026-12`; see [ADR 0001](Documentation/Decisions/0001-lean-community-baseline.md).
