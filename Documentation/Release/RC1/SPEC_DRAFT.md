# RC1 product and acceptance specification — draft 1

28 October 2026 · For owner discussion · Not a release approval

This draft consolidates the implemented contract and lessons from V0–V3. It does not rewrite historical evidence or authorize execution/publication. The support-matrix and benchmark-gate decisions below are owner-confirmed; other changes remain proposals until we agree the roadmap.

## Product promise

An independently versioned, opt-in Vapor companion for exact JSON request/response values, explicitly narrowed typed Codable conversion and reusable offline JSON Schema admission. Its differentiators are decimal/scalar fidelity and visible validation/resource/error boundaries. No throughput advantage is part of the RC1 promise.

One shipping library product, `JSONVapor`; two direct packages, Swift-JSON and Vapor. Keep the four implemented facades (`JSONVaporCodec`, `JSONVaporContentCoder`, `JSONVaporResponse`, `JSONVaporSchema`), the schema-invalid error and public registration/request extensions. No planned API expansion is needed to reach this candidate. Any API change requires a concrete audited use case and review before the freeze.

## Baseline and support

| Dimension | RC1 draft contract |
|---|---|
| Required Mac | Native ARM64, macOS 27, identified Swift 6.4 tool roles |
| Required Linux | Native x86_64, initial Ubuntu 24.04 qualification, identified Swift 6.4 tools |
| Linux ARM64 | Deferred by owner; no RC1 support claim |
| Direct dependency baseline | Swift-JSON 1.5.1 and Vapor 5.0.0-beta.4, exact pins pending any separate compatibility decision |
| Reproducibility | Root reference lock retained; examples/tools keep genuine independent locks; fresh consumer resolves its own graph |
| Version | Proposed `0.1.0-rc.1`; not chosen/tagged/published by this draft |
| Compatibility claim | The executed baseline and supported matrix; no blanket compatibility with all Vapor 5 versions |
| Security maturity | Prerelease integration, with an agreed disclosure route and explicit limits; no blanket production-safety guarantee |

Do not lower macOS deployment, upgrade tools/pins or modify upstream as an incidental fix. A selected version change opens a deliberate graph/API/platform requalification task. This draft makes no statement that the audited pins are the latest available releases.

## Invariants

| Boundary | Required behavior |
|---|---|
| Exact JSON | Strict whole-document admission, exact decimal mathematics, decoded Unicode scalar member identity, duplicate decoded-key rejection, null/absence distinction and complete serialization before success |
| Typed Codable | One explicit requested Swift domain; numeric/key narrowing and Date/Data strategies declared; no universal losslessness or Foundation byte-parity promise |
| Content registration | Explicit `.json` opt-in before Application construction; unrelated media types and independent applications preserved |
| Metadata | Defaults and per-call override semantics preserved; adapter state cannot leak per-request values; caller-owned Sendable metadata is not magically deep-cloned |
| Encoding | Vapor-compatible append behavior on success; supplied body/headers remain unchanged when encoding fails or cancellation prevents publication |
| Schema | Startup compilation through public Swift-JSON interfaces; completed false verdict distinct from compilation/evaluation/resource/cancellation failure; no implicit external network resolution |
| Schema source convenience | Default balanced parsing/document admission is distinct from schema compilation/evaluation options; explicit larger admission uses a separately prepared document |
| Resources | Transport collection and parse/coding/writing/schema quotas are separate finite stages; no combined CPU/RSS/wall-clock budget is claimed |
| HTTP policy | The host owns statuses and bounded/redacted bodies/logs; classify syntax, client budgets, invalid schema and operational failures separately; never blanket-map all errors to 400/422 |
| Cancellation/transport | No successful JSON publication after observed cancellation/failure; record actual qualified HTTP/1.1 outcomes, including the pinned empty-500/close fallback; do not claim every cancellation is 503 |
| Concurrency | Immutable facades and independent invocation state; concurrent successes plus an independent failure preserve data/context ownership |

The demo is a reproducible engineering host policy, not a production deployment template. It does not promise authentication, TLS, rate limiting, all middleware configurations, HTTP/2/3 behavior or automatic cancellation of work when any client disconnects.

## Required release evidence

These are proposed acceptance requirements, not passes granted by the draft.

| ID | Requirement | Completion evidence |
|---|---|---|
| R1 | Agreed contract, API and dependency baseline | Reviewed specification/decision log, public API inventory, unchanged or explicitly approved pins/platforms |
| R2 | Trustworthy checks | Strict type-sensitive/scalar-exact HTTP oracle with synthetic negative controls; required tooling runs on a clean checkout with explicit supported scope |
| R3 | Both required native platforms | Full Debug/Release suites; public consumer; separate runnable demo and real TCP exact/schema/resource/confidentiality/concurrency/cancellation/transport witnesses |
| R4 | Consumer/graph isolation | Reference-lock verification plus genuine independent consumer lock; no benchmark peer in shipping reachability; no `@testable`/private shim in the consumer |
| R5 | Runtime safety | Proposed default: full ASan suite on both required platforms; instrumented demo/TCP on at least one required native platform, reported separately; supported adapter diagnostics scoped accurately |
| R6 | Thread safety decision | Actual relevant TSan runtime execution on a supported native lane, or a narrowly approved compiler-blocker exception with ordinary controls/reproducer and remaining runtime risk explicit |
| R7 | Clean repeatability | Actual clean automated execution on the required Mac/Linux targets; pinned and revalidated runner/tool resources, active capacity/runtime guards and retained failure receipts |
| R8 | Release usability/ownership | Compiled public examples, current platform/limitations/error guides, accurate changelog, maintainer-controlled disclosure route and reviewed release-graph notices |
| R9 | Candidate freeze | Source/locks/graph/tools/test counts/HTTP/safety/CI evidence tied to final relevant inputs; reproducible candidate archive/install check and explicit owner decision |

R5's precise sanitizer matrix and R6's exception policy need discussion before implementation is committed. A compiler block is never a sanitizer pass. Missing native Linux x86_64 cannot be substituted by an exception for a platform we explicitly require. If a TSan exception is accepted, the public ledger must continue saying runtime checks are blocked, and the approval must identify the exception rather than claim every safety gate passed.

Use the full intended suites and explain any exclusions. Current counts (28 functions / 36 invocations, 60 TCP) are historical baseline observations, not permanent target numbers or permission to keep future missing cases green. Documentation-only changes need not reset unchanged native code evidence; relevant source, graph, compiler or harness changes require the corresponding checks again.

## Separate evidence track

Controlled Foundation / Swift-JSON / YYJSON timings do not block RC1. Native benchmark correctness, clear incompatible rows and honest not-run status remain useful. Before publishing numbers, close the validator type gap and controller lifecycle coverage, then complete admitted native collection and the actual raw-to-summary chain.

Keep the same verified original inputs, common typed model, full observable consumption, all exclusions and the explicit finite Canada policy. Current 13/15 eligibility is a baseline observation, not a quota to manufacture. NewCodable and historical-model reproduction remain not-run/not-established. No timing result implies CPU/allocation/instruction/HTTP throughput, platform qualification or sanitizer success.

## Deferred work and authority

Linux ARM64, lower Apple deployment, WASI HTTP, Android/Windows/musl, Content Collections, streaming, external schema registry API, ORM/Fluent integration, NewCodable adapters, an end-to-end global meter and extended performance/profiler lanes are outside RC1.

Agreeing a roadmap authorizes only the implementation scope we explicitly accept. Pushes, tags, repository creation, publication, CI enablement/dispatch, upstream changes and paid infrastructure still require separate maintainer instruction. Local candidate readiness and public release are distinct decisions.
