# V0 acceptance gate ledger — all PENDING until Codex receipts

> Historical V0 brief/ledger. Current RC1 decisions and the owner-approved Swift-JSON 1.7.0/tool-role rebaseline are recorded in [the RC1 decision log](../Release/RC1/DECISIONS.md). Preserve this ledger's original scope; use the RC1 handshake for new execution evidence.

The bootstrap is **not accepted merely because files and tests exist**. Every positive label must cite a compiler/run command, exit status, environment, source tree hash, package lock, and a stable count of executed tests. Incompatible or unavailable platforms stay unqualified.

| Gate | Priority | Required work | Pass evidence |
|---|---|---|---|
| G0 | P0 | Clean repo baseline, inspect exact pinned upstream APIs, compare source pins and package manifest, Swift 6.4/Xcode/Linux preflight | `Package.resolved`, compiler/SDK, no unexplained changes |
| G1 | P0 | Compile `JSONVapor` and native tests on actual Swift 6.4 with actual Vapor 5.0.0-beta.4 and Swift-JSON 1.5.1 | Debug/Release build+test logs, public consumer |
| G2 | P0 | Exact raw JSON + Codable + schema correctness: numeric/key collisions, null/presence, duplicate/invalid, userInfo, async cancellation and finite limits | Negative and positive executed tests; failure taxonomy |
| G3 | P0 | Vapor HTTP in-memory and live localhost socket tests including bodies, Content-Type, status, concurrency/isolation, error disclosure | 16+ requests, actual status/body/header receipts |
| G4 | P1 | macOS/Linux portability and sanitizer gates | ASan and TSan outcomes or minimized dependency/compiler block, no false claims |
| G5 | P1 | Example server and benchmark fixture preparation on compatible systems; peer parity/measurement audit | Demo request receipts; benchmark JSONL with verified fixture byte hashes |
| G6 | P1 | Docs, license, release support and platform matrix; README examples compiled as independent client | Source-verified public API docs and external consumer build |
| G7 | P1 | Final dossier and maintainer review | GO / CONDITIONAL / HOLD with signed decision and evidence index |

## Essential correctness cases

1. Large decimal `9007199254740993` remains distinguishable from nearest binary-float neighbor on direct JSON path.
2. Fraction `0.1` stays exact JSON; decoding to `Double` is a typed projection, not an exact JSON guarantee.
3. Canonically equivalent but scalar-distinct keys can coexist in raw JSON, including order/serialized roundtrip.
4. Identical decoded scalar duplicate keys are rejected even if escaped differently.
5. Literal JSON null and missing field are distinct at the exact interface.
6. UTF-8 with combining marks, astral Unicode and escaped unpaired surrogate error.
7. Nonfinite Double on Codable encoding rejects without mutating the provided HTTP body/headers.
8. Binary Data and dates adhere to the configured JSONCodingOptions and Vapor userInfo forwarding.
9. Prepared Draft2020-12 schema validates reusable independent calls; false ≠ operational throw.
10. Unresolved external schema reference yields compilation error, no network activity.
11. Resource exhaustion at parsing, writing and schema evaluation never turns into status 200.
12. Cancellation before acceptance and after meaningful owned work terminates correctly.
13. Actual Vapor in-memory route returns exact JSON bytes/media type and accepted status.
14. Live localhost HTTP POST includes valid, malformed, schema-invalid, over-budget and cancelled cases.
15. 16+ concurrent requests preserve exact values and never share request secrets/headers.
16. Changing `.json` coder leaves `.jsonAPI` and other registered Vapor content types unchanged.
17. Invalid route never writes arbitrary schema detail, source bytes or tokens to response/logs.
18. Response model never uses a Foundation `[String: Any]` intermediary on exact path.
19. Linux x86_64 and Linux ARM64 are independently run; no extrapolated cross-target success.
20. Fresh clean extraction of source archive produces matching API, fixture, tests and artifact hashes.

## Beyond first RC

Android/Bionic, WASI **Vapor** hosting, lower macOS deployment and NewCodable production parity are distinct projects. They are not hidden, skipped, or counted as passed in the G7 ledger. The stable API is also not authorized to claim `JSONVapor` has a single end-to-end resource meter until such a meter exists and passes adverse tests.
