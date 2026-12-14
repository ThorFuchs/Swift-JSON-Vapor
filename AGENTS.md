# Working in Swift-JSON-Vapor

`JSONVapor` is a small opt-in adapter: This is the Vapor 4 line (branch `vapor4`, `1.x`): Swift-JSON as Vapor 4's `application/json` content coder, exact JSON request/response helpers and offline JSON Schema validation. It is meant as a contribution to the Swift on Server community, not as a replacement for Vapor's default coder.

## Build and test

```sh
swift build
swift test
```

A change is done when its tests exist, `swift test` passes and CI is green on Linux and macOS. Do not create evidence folders, dossiers, receipts or manifests; CI and tests are the evidence.

## Rules

- **Package boundary:** one library product, `JSONVapor`; direct dependencies are Swift-JSON and Vapor only. A new dependency needs an ADR.
- **Versions:** depend on version ranges (`from:`), not exact pins, so consumers can resolve together with their other packages.
- **Platforms:** Linux first, macOS 15 (Swift-JSON's minimum). No iOS, tvOS, watchOS or visionOS.
- **Global content:** Vapor 4's `ContentConfiguration.global` is process-wide; HTTP tests that change it live in one `.serialized` suite.
- **HTTP errors:** request-side rejections are `AbortError`s with 4xx status (ADR 0002); reasons never contain request bytes.
- **Exactness:** the exact path never goes through `Double`, `Any` or Foundation JSON. Typed `Codable` conversion must fail instead of silently narrowing.
- **Errors:** keep syntax, schema-false, resource limit, cancellation and transport failures distinct. Never log request bodies or schema details.
- **Concurrency:** Swift 6 language mode, strict concurrency, no `@unchecked Sendable`.
- **Decisions:** short ADRs in `Documentation/Decisions/`, only for public API, dependency or platform changes.
- **Versioning:** SemVer tags without `v` prefix; major tracks the Vapor major: `main` = Vapor 5 = `2.x` (`2.0.0-beta.N` while Vapor 5 is beta), `vapor4` = Vapor 4 = `1.x`. Fix on `main` first, then port to `vapor4` (ADR 0003).
- **Owner approval:** don't push to `main`, tag, publish or open upstream issues/PRs at Vapor without the owner's approval.
