# ADR-001 — Standalone integration repository

**Status:** approved architectural direction; bootstrap not released.

Decision: `Swift-JSON-Vapor` is a sibling repository to Swift-JSON, containing an independently versioned SwiftPM product `JSONVapor`. The product depends on published Swift-JSON products `JSON` and `JSONSchema` and Vapor 5. It must not change the Swift-JSON root manifest, reduce core portability, or import a third JSON parser at runtime.

Reasons: users who only need exact JSON shouldn't resolve Vapor's server dependency graph; Vapor compatibility should progress independently; production Linux/Apple qualification differs from WASI; and experimental benchmarks must never contaminate runtime installation.

The initial manifest pins Swift-JSON 1.5.1 and Vapor 5.0.0-beta.4 exactly. New versions require a separate source/API compatibility check, minimum deployment review and test receipts. After accepted RC, carefully chosen semver ranges can replace exact bootstrap pins while `Package.resolved` remains reproducible for examples/tools.

Names: GitHub repo `Swift-JSON-Vapor`, SwiftPM product/module `JSONVapor`, library API `JSONVaporCodec`, `JSONVaporContentCoder`, `JSONVaporResponse`, `JSONVaporSchema`.
