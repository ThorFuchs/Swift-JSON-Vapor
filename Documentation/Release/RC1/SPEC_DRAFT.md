# RC1 product and acceptance specification — draft 1

Draft started 28 October 2026 · Decisions updated 29 October 2026 · Not a release approval

This draft consolidates the implemented contract and lessons from V0–V3. It does not rewrite historical evidence or authorize execution/publication. The support matrix, separate benchmark track, TSan exception policy, ASan coverage matrix, dependency/toolchain baseline, feature freeze, planned candidate identity, private security contact, two-step release approval model and explicitly initiated RC1 release execution with automated verification are owner-confirmed; other changes remain proposals until we agree the roadmap. See [the decision log](DECISIONS.md).

## Product promise

An independently versioned, opt-in Vapor companion for exact JSON request/response values, explicitly narrowed typed Codable conversion and reusable offline JSON Schema admission. Its differentiators are decimal/scalar fidelity and visible validation/resource/error boundaries. No throughput advantage is part of the RC1 promise.

One shipping library product, `JSONVapor`; two direct packages, Swift-JSON and Vapor. The owner-confirmed feature freeze retains the four implemented facades (`JSONVaporCodec`, `JSONVaporContentCoder`, `JSONVaporResponse`, `JSONVaporSchema`), the schema-invalid error and public registration/request extensions. Defect fixes, verification improvements, documentation, qualification work and necessary contract clarifications remain in scope. Any necessary public API change requires focused review and affected requalification; new framework capabilities are deferred beyond RC1.

## Baseline and support

| Dimension | RC1 draft contract |
|---|---|
| Required Mac | Native ARM64, macOS 27, identified Swift 6.4 tool roles |
| Required Linux | Native x86_64, initial Ubuntu 24.04 qualification, identified Swift 6.4 tools |
| Linux ARM64 | Deferred by owner; no RC1 support claim |
| Direct dependency baseline | Owner-approved D10 rebaseline: Swift-JSON 1.7.0 and Vapor 5.0.0-beta.4, exact pins |
| Tool/deployment baseline | Owner-confirmed freeze: Swift 6.4, installed Swift 6.4 release PM / Xcode 27.2 Swift 6.4.2 profile and macOS 27 deployment; native Linux tool qualification still required |
| Benchmark peer baseline | Existing swift-yyjson 0.6.0 pin, isolated in Tools/Benchmarks |
| Reproducibility | Root reference lock retained; examples/tools keep genuine independent locks; fresh consumer resolves its own graph |
| Version | Owner-confirmed planned identity: `0.1.0-rc.1`; not tagged or published, qualification/release approval still required |
| Compatibility claim | The executed baseline and supported matrix; no blanket compatibility with all Vapor 5 versions |
| Security maturity | Prerelease integration, with an agreed disclosure route and explicit limits; no blanket production-safety guarantee |
| Private security contact | Owner-approved [thorfuchs@outlook.com](mailto:thorfuchs@outlook.com), documented in the security policy; no guaranteed response/resolution timeframe specified |

Do not lower macOS deployment, upgrade tools/pins or modify upstream as an incidental fix. A selected version change opens a deliberate graph/API/platform requalification task. This draft makes no statement that the audited pins are the latest available releases.

The [29 October publication handshake](SWIFT_JSON_HANDSHAKE.md) verifies Swift-JSON 1.7.0 and proposes exact adoption with an identified installed Mac profile. The owner approved adoption in D10, superseding D05 for Swift-JSON and the Mac compiler build. Genuine lock generation and affected native requalification are tracked in the handshake status. The [prepared release approval workflow](RELEASE_APPROVAL_WORKFLOW.md) makes baseline adoption, candidate readiness and public-operation authorization separate recorded decisions.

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
| R5 | ASan coverage — owner confirmed | Full shipping test suite under ASan on macOS ARM64 and native Linux x86_64; instrumented demo/live TCP on at least one of those platforms; instrumented binary/runtime and actual results identified separately |
| R6 | Thread safety policy — owner confirmed | Pursue actual relevant TSan runtime execution on a supported native lane; an exception requires proof of an external compiler blocker and separate owner acceptance under the conditions below |
| R7 | Clean repeatability | Actual clean automated execution on the required Mac/Linux targets; pinned and revalidated runner/tool resources, active capacity/runtime guards and retained failure receipts |
| R8 | Release usability/ownership | Compiled public examples, current platform/limitations/error guides, accurate changelog, maintainer-controlled disclosure route and reviewed release-graph notices |
| R9 | Candidate freeze | Source/locks/graph/tools/test counts/HTTP/safety/CI evidence tied to final relevant inputs; reproducible candidate archive/install check and explicit owner decision |
| R10 | Public documentation / repository hygiene — owner confirmed D14 | [Public-readiness acceptance](PUBLIC_READINESS.md), including public entry points, native API DocC, compiled examples, verified static site and explicitly authorized GitHub Pages deployment; hosted verification before publication completion |

R5's ASan matrix is agreed. An unresolved memory-safety finding blocks RC1; inadequate capacity leaves the requirement open. Ordinary tests do not substitute for instrumented execution. No ASan exception has been granted. Supported adapter diagnostics remain separately scoped and do not substitute for sanitizer runtime evidence.

R6's policy is agreed: pursue a genuine TSan pass, with a narrow exception available only for a proven external compiler blocker. A particular exception requires an isolated reproducer and ordinary-build controls, all other agreed RC1 requirements passing, explicit disclosure that TSan runtime checks remain unqualified, and separate owner acceptance before RC1 approval. An actual race finding blocks RC1 pending resolution. Approving this policy does not waive the existing blocker.

A compiler block is never a sanitizer pass. Missing native Linux x86_64 or inadequate capacity cannot be substituted by this compiler-blocker exception. If an exception is accepted, the public ledger must retain the blocked runtime status and identify the exception rather than claim every safety gate passed. Reassess any exception before a stable release.

Use the full intended suites and explain any exclusions. Current counts (28 functions / 36 invocations, 60 TCP) are historical baseline observations, not permanent target numbers or permission to keep future missing cases green. Documentation-only changes need not reset unchanged native code evidence; relevant source, graph, compiler or harness changes require the corresponding checks again.

## Separate evidence track

Controlled Foundation / Swift-JSON / YYJSON timings do not block RC1. Native benchmark correctness, clear incompatible rows and honest not-run status remain useful. Before publishing numbers, close the validator type gap and controller lifecycle coverage, then complete admitted native collection and the actual raw-to-summary chain.

Keep the same verified original inputs, common typed model, full observable consumption, all exclusions and the explicit finite Canada policy. Current 13/15 eligibility is a baseline observation, not a quota to manufacture. NewCodable and historical-model reproduction remain not-run/not-established. No timing result implies CPU/allocation/instruction/HTTP throughput, platform qualification or sanitizer success.

## Deferred work and authority

Linux ARM64, lower Apple deployment, WASI HTTP, Android/Windows/musl, Content Collections, streaming, external schema registry API, ORM/Fluent integration, NewCodable adapters, an end-to-end global meter and extended performance/profiler lanes are outside RC1.

Agreeing a roadmap authorizes only the implementation scope we explicitly accept. Pushes, tags, repository creation, publication, CI enablement/dispatch, upstream changes and paid infrastructure still require separate maintainer instruction. Local candidate readiness and public release are distinct decisions.

D11 confirms two separate owner approvals: first the exact candidate commit, archive/evidence hashes and qualification record after the required gates are satisfied; then the named public release operations and destination. A specific permitted TSan exception requires separate acceptance under D03. The model is agreed; no candidate approval or publication authorization has been granted.

D12 confirms explicitly initiated RC1 release steps with automated verification after the second approval. An automatic tag/release publication job is deferred until the process is proven and its automation separately reviewed and authorized. Policy adoption enables no CI workflow and authorizes no public operation.

D13 confirms public tag/commit and artifact checksum verification plus a fresh published URL/tag consumer resolve/build/run before publication is complete. D14 adds full public documentation and repository hygiene to RC1, including verified hosted GitHub Pages documentation. D15 confirms versioned release references with a current-release landing and clearly separate development documentation. Source commit and observed adapter release metadata are separate identities; RC1 remains explicitly labelled prerelease. Site generation and deployment must identify the approved source and reviewed payload; no deployment is authorized yet.

D16 confirms GitHub Issues for ordinary bugs and non-security support once the repository is public. Verify the actual destination before advertising it. Private security disclosure remains under D08; no general support SLA or remote operation is authorized by adopting the channel.
