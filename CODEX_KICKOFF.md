# Codex launch — Swift-JSON-Vapor V0 / world-class Vapor adapter

> Historical V0 brief/ledger. Current RC1 decisions and the owner-approved Swift-JSON 1.7.0/tool-role rebaseline are recorded in [Documentation/Release/RC1/DECISIONS.md](Documentation/Release/RC1/DECISIONS.md). Preserve this ledger's original scope; use the RC1 handshake for new execution evidence.

**Date:** 2026-10-16. **Mission:** Qualify and harden this scaffold into a polished, opt-in `JSONVapor` SwiftPM package + executable Vapor 5 reference server + reproducible, correctness-gated small JSON peer benchmark. Remain a separate sibling to Swift-JSON, Swift-Liquid and Swift-Liquid-Vapor. No remote publication is authorized.

## Binding baseline

- Root `Swift-JSON-Vapor/Package.swift` pins Swift-JSON **1.5.1**, Vapor **5.0.0-beta.4**, Swift 6.4/language mode 6; one runtime library `JSONVapor`.
- Development-only benchmark package pins swift-yyjson **0.6.0**; NewCodable prototype is **not integrated** in this bootstrap, not a silent dependency.
- Source `JSONVaporCodec.swift` uses public Swift-JSON exact and native Codable interfaces, `JSONVaporContentCoder.swift` conforms to Vapor 5 content protocols, `JSONVaporResponse` bypasses model conversion, `JSONVaporSchema` compiles offline reusable plans.
- The benchmark fixtures match immutable Git blob hashes from `miloyip/nativejson-benchmark` commit `478d5727...`; they are deliberately **not** bundled. Browser, WASI Vapor runtime and Android are out of scope.
- Upstream may advance independently. Do not import unreleased Swift-JSON 1.6-only products or widen declared OS support without direct evidence.

## Immediate review expectations

Treat all starter Swift code as a **candidate**, not proof it compiles against actual released dependencies. Fix any real protocol/API drift in the smallest possible patch. Preserve exact JSON/direct response semantics and specific stage/failure taxonomy. Keep added code/test functions lean; no `@unchecked Sendable`, reflection over private APIs, catch-all error mapping, arbitrary application global state, or implicit network/file I/O.

## Ordered gates

### V0-G0 — Baseline and graph resolution (mandatory)

1. Create a new local repo or topic branch, preserve supplied sources/documents in an initial import commit, and record `git status`, branch and base SHA. Do not push to GitHub.
2. Select real Swift 6.4 (on macOS use installed Xcode 27.2 compiler/SDK/toolchain, on Linux use official 6.4 runtime). Check `swift --version`, `swift package --version`, `xcodebuild -version` (Mac), OS and architectures.
3. `swift package resolve` under one isolated writable cache, capture Package.resolved and source pins. No concurrent SwiftPM jobs. If resolver stalls, isolate Swift-JSON-only, Vapor-only and combined graph with bounded commands and logs, as in the Swift-Liquid-Vapor qualification train.
4. Verify published API signatures of the exact 1.5.1/5.0.0-beta.4 source; fix bootstrap mistakes only. Keep the source counterexamples and failed first attempts.

**Stop rule:** on an unresolved graph or unqualified compiler, return a minimal reproducer; do NOT present local signatures or stub builds as native integration passes.

### V0-G1 — Core Swift 6 correctness and ABI surface

1. Full `swift build` and `swift test` in Debug/Release with strict Swift 6 concurrency. Execute all test functions and parameter cases, not only compile them.
2. Compile an independent public consumer importing `JSONVapor`, `JSON` and `Vapor`, without `@testable` imports. Audit symbol names, doc comments and overload resolution.
3. Retain original source patch identifiers. If the pinned `JSONVaporSchema` API changed, adapt only to **real public** stable symbols.
4. Validate that no YYJSON/benchmark dependency or C module is reachable from the shipping product.

### V0-G2 — Exactness, typed model policy and schema

1. Add full vectors in `Documentation/Qualification/ACCEPTANCE.md`: large/exponent/negative-zero/decimal, scalar-distinct vs duplicate decoded keys, Unicode, malformed UTF-8/trailing bytes, null/presence, structured errors, dates/data, userInfo, unknown schema vocabularies, quota and cancellation.
2. Confirm Codable is a domain projection: errors for unsupported exact keys/integer range; typed Float/Double may round. No Foundation `[String:Any]` inside exact path.
3. Validate value/resource admission and API-specific `JSONParsingOptions`, `JSONWritingOptions`, `JSONCodingOptions`, `JSONSchemaOptions` policies. Document each stage's separate meter and any materialized copying.
4. Tests must prove schema false does not swallow operational `JSONFailure`, `JSONSchemaEvaluationFailure` or cancellation.

### V0-G3 — Vapor HTTP admission, status and confidentiality

1. Compile/run `Examples/VaporServer`; tests first in VaporTesting in-memory mode, then on actual localhost TCP. Execute valid, malformed, invalid-schema, overlimit, bad encoding, repeated/simultaneous requests.
2. Validate ContentConfiguration only changes JSON media type, preserving unrelated/media-type registrations. Confirm `userInfo` forwarded and no shared mutable coder state.
3. Execute 16+ concurrent requests plus independent failing request. Validate response body bytes, `Content-Type`, `Content-Length`, 4xx/5xx classification, no echoed secrets/raw schema diagnostics/log disclosure, cancellation terminality and request isolation.
4. Fix host-owned error boundary rather than adding global catch-all translation. No production-security claims from unit-only test coverage.

### V0-G4 — Apple/Linux/safety qualification

1. Real macOS 27 Swift 6.4 host: Debug/Release, ASan and relevant TSan shared-state tests, warnings-as-errors/strict-memory compilation where supported.
2. Real Ubuntu 24.04 x86_64 and ARM64 Swift 6.4: build/test and HTTP. If ARM64 unavailable, mark **not-run** and retain the runner plan; do not extrapolate.
3. Capture TSan known toolchain/dependency/compiler failures separately with minimal independent reproducer. No broad suppressions; do not edit Vapor/Swift-JSON upstream to silence.
4. Investigate lowering macOS to 26.2 **only** after the separate Swift-JSON Apple deployment-audit gate; keep current version 27 until independently supported.

### V0-G5 — Demonstration and benchmark evidence

1. Verify actual reference server endpoints (`/health`, `/exact`, `/echo`, `/validated`) on target host. Make a small external consumer readme and ensure example runs outside repo root with unambiguous resources/config.
2. Run `fetch_fixtures.py` explicitly, log SHA-256 and source blob identities. Fixture preparation is allowed network; benchmark execution must not fetch.
3. Run B1 DOM and B2 typed Codable benchmarks in Release on the same host. Correctness-gate all comparable rows, including actual semantic differences; report sample distributions, compiler/CPU/OS/power, command and fixture.
4. If NewCodable is available in a matching experimental SDK, prepare a separate *compiler-qualified* adapter. Otherwise emit `not-run`; never substitute issue #3598's measured numbers. Do not benchmark Vapor throughput until B4/B5 HTTP harness is independently available.
5. Add size/instruction/allocations as separately instrumented tools only. Don't invent them from DispatchTime.

### V0-G6 — Community and release readiness

1. Review docs, SourceDocC, licenses, SwiftPM product/platform matrix, no benchmark dependency pollution, upstream attribution and contribution guidelines.
2. Harden CI for untrusted PRs using GitHub-hosted runners only, read-only permissions and pinned actions. No secrets, self-hosted PR execution or automatic tag/publish.
3. Confirm Swift-JSON/Vapor compatibility and future portable context with no false WASI HTTP/Android claims.
4. Produce a clear position for Vapor maintainers: *opt-in exact JSON + schema admission complementing NewCodable*, not a core replacement ask.

### V0-G7 — Freeze and return

Prepare `Swift-JSON-Vapor-V0-Return-YYYY-MM-DD.zip` per `Documentation/Qualification/RETURN_CONTRACT.md`. Include exact source hashes, lock file, native commands/logs, source/branch diff and all gates with `passed/failed/blocked/not-run`. Give one clear disposition: **GO**, **CONDITIONAL** or **HOLD**. Do not publish/tag/merge/push without approval. Recommend the next scope but do not implement a full content collections system in this train.

## Original source authority

- `ThorFuchs/Swift-JSON` v1.5.1, `Sources/JSON/Codec/JSONParser.swift`, `JSONWriter.swift`, `Coding/JSONValue{Encoder,Decoder}.swift`, `Sources/JSONSchema/Compilation/JSONSchemaCompiler.swift`.
- `vapor/vapor` 5.0.0-beta.4, `Sources/Vapor/Content/ContentCoders.swift`, `ContentConfiguration.swift`, `Sources/Vapor/Response/Response.swift`, `Sources/VaporTesting/withApp.swift`.
- `mattt/swift-yyjson` v0.6.0, `Package.swift`, `Sources/YYJSON/{Decoder,Value}.swift`.
- Vapor issue #3598, Oct 10–12 2026, maintainer NewCodable discussion. **Not a repository endorsement.**

### Success criterion

A Vapor developer can add one documented product, configure one opt-in codec, parse an exact request, validate against a compiled schema, return an exact response, run a complete example and audit reproducible benchmark outcomes. Every meaningful correctness/platform/performance claim is tied to executable evidence. Release remains human-gated.
