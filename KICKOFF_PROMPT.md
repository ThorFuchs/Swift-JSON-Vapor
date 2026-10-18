# Ready-to-paste Codex kickoff

Please take over the attached `Swift-JSON-Vapor` repository bootstrap as a **separate** SwiftPM sibling project, using `AGENTS.md` and `CODEX_KICKOFF.md` as the binding brief. First import and freeze the candidate baseline on a topic branch; then execute gates V0-G0 through V0-G7 in order with real Swift 6.4, released Swift-JSON 1.5.1 and Vapor 5.0.0-beta.4.

This starter source is **not yet native-qualified**, so your first task is to resolve the real dependency graph, compile and correct any API mismatches, and run all Debug/Release integration tests. Preserve strict JSON numeric/scalar semantics; keep exact `JSON` HTTP paths separate from typed Codable; apply schema validation only through public Swift-JSON interfaces; no silent catch-all error handling. Do not change upstream Swift-JSON or Vapor, or import unreleased APIs.

Keep the benchmark in its separate Tools package. Acquire original `twitter`, `citm_catalog`, `canada` fixtures using its pinned Git-blob verifier, run correctness-gated same-host Foundation / Swift-JSON / YYJSON lanes, and record new timing receipts. Experimental NewCodable remains `not-run` unless an independently pinned and compiled adapter is available. No historical Vapor issue #3598 numbers may be reported as our own results.

Prioritize a verified Vapor 5 demo with real HTTP receipts, request isolation, resource/error classification, external public consumer, macOS/Linux reproducibility and sanitizer evidence. Do not widen macOS deployment merely by editing its manifest, do not imply WASI HTTP support, and do not implement Content Collections during this run.

Finally return one full ZIP with source/patch/git state, `Package.resolved`, source hashes, receipts and an explicit GO/CONDITIONAL/HOLD disposition as required by `Documentation/Qualification/RETURN_CONTRACT.md`. Do not push, tag, publish, create GitHub repositories or open PRs/issues without a separate maintainer instruction.
