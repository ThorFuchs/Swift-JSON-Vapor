# Shared baseline handshake — preparation

29 October 2026 · Source review only · Candidate not adopted

The first proposed common JSON identity is released Swift-JSON 1.7.0 at `8557badef562cf2f059e964c113d4a7f60ecbe6c`, already selected and qualified in JSONVapor's scoped Mac lanes. Content currently selects `1a0306d076a08c8c43281f91412a11cd744ff3f6`. A candidate Content manifest would select the 1.7.0 commit explicitly, then regenerate its own lock and qualify its affected public APIs, codec, report, persistent-byte and external-consumer behavior. This is a review candidate, not a change to either shipping manifest or an assertion that Content is compatible.

The application must verify the actual lock's selected commit against the agreed identity. The recorded full-stack resolver returned success while selecting Content's older JSON revision. A checked lock and matching managed checkouts are required before compiling the composite host. The separately pinned NIO SSL revision also requires source, API and native qualification; selecting one common version or revision needs review of the real combined constraints and lock. Existing transitive lock differences do not by themselves establish incompatibility.

## Swift-JSON 1.7.0 / Content T15 source crosswalk

| Content requirement | Observed released public surface | Qualification consequence |
|---|---|---|
| Product availability | `Package.swift` declares `JSONTransform` | Candidate can be inspected and compiled in a dedicated consumer after baseline selection; no T15 pass follows |
| Compile and evaluate | `JSONTransformProgram.compile` and synchronous `withExecution` expose bounded scoped execution and `JSONOperationReport` | Map budgets, cancellation, errors, completion and actual reports through public APIs; compile/run the exact selected graph |
| Value output and lifetime | `JSONTransformExecution.next()` returns `JSONTransformOutput?`; its public `value` is JSON and its reservation is owned by the output handle | Null and EOF remain distinct; verify alias/handle lifetime and actual work settlement |
| Persistent canonical program codec | Inspected public program has source compilation but no public program encode/decode route | Full plan codec remains blocked until an actual public contract or separately reviewed alternative is qualified; preserve all required sections |
| View owner/ordinal membership | Inspected output carrier exposes JSON value, with no public source-owner or ordinal/token channel | S06 requires validated membership, including equal JSON belonging to distinct owners. Do not recover identity through equality or fabricated IDs; reject unsupported profiles |
| Core JSON/schema compatibility | Released 1.7.0 has public JSON, JSONSchema and JSONStreaming products | Product names alone do not prove Content's APIs, reports or canonical bytes remain compatible; execute the owning tests and consumer against a genuine re-resolved lock |

Sources: retained [1.7.0 manifest](Evidence/References/Swift-JSON/8557badef562cf2f059e964c113d4a7f60ecbe6c/Package.swift), [Content S12 numeric contract](Evidence/References/Content/Documentation/Specification/S12/specification/S12-LIQUID-PROJECTION.md), and the 1.7.0 `JSONTransformProgram.swift` / `JSONTransformExecution.swift` from the exact source checkout identified below. Content's current T15 task and S06 view contract remain the authority for Content requirements.

## Next executable checks

1. Freeze a clean Content candidate from a named commit, retain its existing lock and source, and prepare a separate candidate with only the reviewed JSON pin change. Generate a genuine lock with the approved native toolchain and verify all managed checkouts, including NIO SSL and transitive changes.
2. Build/test the dependency-ready Content Core and independent public consumer on that exact candidate. Compare exact JSON number/key behavior, schema results/reports, error categories and stored canonical bytes with the original selected graph. Keep guards for unsupported products.
3. Resolve a fresh composite consumer and explicitly assert both JSON and Vapor commit identities. Investigate the NIO SSL constraint and all transitive drift. A zero exit without identity checks is not acceptance.
4. Qualify the existing two-adapter ordinary host on its own reviewed lock: one Vapor application, independent exact/typed JSON and HTML routes, 16 concurrent successes and independent failures, confidentiality, cancellation and cleanup. Do not call it a Content rich-host pass.
5. Proceed with the separately owned rich Liquid/Content adapter only after its actual candidate, issuer, ownership and API prerequisites are accepted. Execute its full generation, placement and lifetime witnesses before claiming integrated delivery.

## Current execution boundary

The actual shared filesystem had about 2.5 GiB available when this tranche began, below the existing 4 GB start reserve and 2 GB active floor for the combined resolution. No fresh resolver or native build was launched. The prior 32-/33-pin resolutions and their mismatched baseline remain the latest executed cross-stack evidence. Native Linux, sanitizers and clean CI remain open. The audit and these instructions are local working changes on `codex/server-stack-integration-audit`.
