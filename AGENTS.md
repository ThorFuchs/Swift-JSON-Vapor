# Codex / agent contract: Swift-JSON-Vapor

1. Read `README.md`, `CODEX_KICKOFF.md`, `Documentation/Architecture/*` and `Documentation/Qualification/ACCEPTANCE.md` before editing.
2. This ZIP is a **bootstrap candidate**, not an accepted release. Preserve accurate unqualified labels until native commands pass.
3. Create a dedicated topic branch; preserve a clean `main`. Do not push, tag, publish, open upstream issues or modify Swift-JSON/Vapor upstream without explicit maintainer instruction.
4. Pin Swift-JSON 1.9.0 and Vapor 5.0.0-beta.4 (owner-approved rebaseline, 11 November 2026; see Docs/ADR/0002-swift-json-1.9.0.md). If a pin is incompatible, return a minimal reproducer and a proposed change; don't silently advance.
5. Keep the runtime root manifest to its two upstream packages and one shipping library product. YYJSON and NewCodable stay in `Tools/Benchmarks` only.
6. Prefer real public APIs over reflection/private symbols. Do not introduce unsafe `Sendable` assertions or `@unchecked Sendable` to suppress errors.
7. Preserve exact JSON decimal and Unicode key identity in direct paths. Model conversion must declare any narrowing.
8. Parsing, validation, resource failure, cancellation and transport error are separate categories. Do not catch-all to 400/422.
9. Validate full body and schema before returning success. Never log a rejected body, arbitrary schema detail or secret header.
10. Keep Debug, Release, sanitizer, Linux and independent public-consumer evidence distinct. A test plan is not a test pass.
11. Benchmark peer datasets only with pinned bytes; run on same host and same work boundary. Never claim historical Vapor issue numbers as newly reproduced.
12. Return reproducible command logs, exact source hashes, git status/diff, qualification matrix, blockers and the next decision. Include changed source, tests and lockfile.

13. Follow the lean workflow in `Docs/ADR/0001-lean-process.md`. Keep prior qualification records as historical evidence; new source and graph changes need their own actual checks.
