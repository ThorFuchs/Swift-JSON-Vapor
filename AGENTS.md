# Working in Swift-JSON-Vapor

`JSONVapor` is a small opt-in adapter: Swift-JSON as Vapor 5's `application/json` content coder, exact JSON request/response helpers and offline JSON Schema validation. It is meant as a contribution to the Swift on Server community, not as a replacement for Vapor's default coder.

## Build and test

```sh
swift build
swift test
```

A change is done when its tests exist, `swift test` passes, `Scripts/build_site.py` builds and checks the website and CI is green on Linux and macOS. Do not create evidence folders, dossiers, receipts or manifests; CI and tests are the evidence.

## Rules

- **Package boundary:** one library product, `JSONVapor`; direct dependencies are Swift-JSON and Vapor only. A new dependency needs an ADR.
- **Versions:** depend on version ranges (`from:`), not exact pins, so consumers can resolve together with their other packages.
- **Platforms:** Linux first, macOS as supported by Vapor 5 (macOS 27). No iOS, tvOS, watchOS or visionOS.
- **Vapor traits:** the adapter enables none of Vapor's optional traits (`traits: []`); applications choose their own.
- **HTTP errors:** request-side rejections are `AbortError`s with 4xx status (ADR 0002); reasons never contain request bytes.
- **Exactness:** the exact path never goes through `Double`, `Any` or Foundation JSON. Typed `Codable` conversion must fail instead of silently narrowing.
- **Errors:** keep syntax, schema-false, resource limit, cancellation and transport failures distinct. Never log request bodies or schema details.
- **Concurrency:** Swift 6 language mode, strict concurrency, no `@unchecked Sendable`.
- **Documentation:** the website and its checked requests are described in [Documentation/Site](Documentation/Site/README.md); its shared files are the same in Swift-JSON-Macros and Swift-JSON-Hummingbird. The site also documents the newest tag of `vapor4`.
- **Decisions:** short ADRs in `Documentation/Decisions/`, only for public API, dependency or platform changes.
- **Versioning:** SemVer tags without `v` prefix; major tracks the Vapor major: `main` = Vapor 5 = `2.x` (`2.0.0-beta.N` while Vapor 5 is beta), `vapor4` = Vapor 4 = `1.x`. Fix on `main` first, then port to `vapor4` (ADR 0003).
- **Owner approval:** don't push to `main`, tag, publish or open upstream issues/PRs at Vapor without the owner's approval.
