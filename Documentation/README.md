# Documentation

This is the source documentation for the RC1 engineering preview. The recorded execution results below used the older Swift-JSON 1.7.0 baseline; the new 1.9.0 graph remains unqualified. Native DocC, seven executable public examples and a local static preview passed their scoped checks on macOS ARM64; see [the evidence](Release/RC1/NativeDocumentation-2026-10-29/README.md). GitHub Pages deployment is required for RC1 and has not been performed.

## Start here

| Need | Guide |
|---|---|
| Select the product, baseline and supported scope | [Package README](../README.md) |
| Install locally and reproduce native checks | [Getting started](GettingStarted.md) |
| Understand the API | [JSONVapor DocC source](../Sources/JSONVapor/Documentation.docc/JSONVapor.md) |
| Keep exact HTTP values separate from models | [Exact JSON and HTTP](../Sources/JSONVapor/Documentation.docc/ExactJSONAndHTTP.md) |
| Configure Codable and per-call context | [Typed content and context](../Sources/JSONVapor/Documentation.docc/TypedContentAndContext.md) |
| Compile schemas and classify failures | [Offline schemas and failures](../Sources/JSONVapor/Documentation.docc/OfflineSchemaAndFailures.md) |
| Understand limits, cancellation and host policy | [Resources and cancellation](../Sources/JSONVapor/Documentation.docc/ResourcesAndCancellation.md) |
| Build and qualify the documentation | [Documentation tooling](DocumentationTooling.md) |

The [demo](../Examples/VaporServer/README.md) is a separate executable host. The [public consumer](../Examples/PublicConsumer/README.md) uses ordinary imports and its own graph. Neither a guide nor a planned command substitutes for executed results.

## Contracts and evidence

The [RC1 decision log](Release/RC1/DECISIONS.md), [specification](Release/RC1/SPEC_DRAFT.md), [baseline handshake](Release/RC1/SWIFT_JSON_HANDSHAKE.md) and [current qualification ledger](Release/RC1/CURRENT_QUALIFICATION.md) identify the accepted baseline and remaining gates. [Public readiness](Release/RC1/PUBLIC_READINESS.md) covers the documentation/repository quality bar; [the approval workflow](Release/RC1/RELEASE_APPROVAL_WORKFLOW.md) separates candidate review from publication.

[Exactness](Architecture/EXACTNESS_AND_CODABLE.md), [HTTP/schema/security boundaries](Architecture/HTTP_AND_SCHEMA_SECURITY.md), [architecture](Architecture/OVERVIEW.md) and [platforms](Architecture/PLATFORMS.md) explain the underlying contracts. The [pinned host error policy](Qualification/V0_5/ERROR_POLICY.md) is historical policy/evidence; use the current handshake for the graph under which behavior was most recently executed.

V0–V3 qualification packets retain their original dates, dependencies and dispositions. They are engineering history, not an alternative current installation guide. Benchmark correctness and timings stay in the separate [Tools package](../Tools/Benchmarks/README.md). No performance claim follows from test or build durations.

[Server stack integration](Integration/README.md) records the cross-repository audit and proposed combined-host acceptance gates. It preserves independent package ownership and release scope; it does not claim complete Content/rich-host integration.

[macOS ARM64 ASan evidence](Release/RC1/ASan-2026-10-30/README.md) records the shipping suite and instrumented demo TCP pass; the TSan gates remain open.
[Recorder controls](Release/RC1/Recorder-2026-10-30/README.md) cover isolated package source identities and synthetic profile tests; they do not establish clean CI.
[Codespaces ASan handoff](Release/RC1/Codespaces-2026-10-30/RUNBOOK.md) preserves the original pre-execution plan.
[Linux x86_64 ASan evidence](Release/RC1/LinuxASan-2026-10-30/README.md) records a Swift Testing pass and a separately reproduced XCTest-process leak. The historical zero-case XCTest count is not a reliable inventory because indexing was disabled; see the [discovery controls](Release/RC1/CISafety-2026-10-30/README.md).
[Linux native qualification](Release/RC1/LinuxNative-2026-10-30/README.md) records Debug/Release, scoped diagnostics, independent consumer and demo TCP passes, the XCTest ownership investigation and the isolated Linux TSan compiler blocker.
