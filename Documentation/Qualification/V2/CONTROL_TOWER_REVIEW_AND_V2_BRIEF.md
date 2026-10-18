# Swift JSON Vapor V1 review and V2 briefing

18 October 2026 · For Thorsten Fuchs and the local Swift-JSON-Vapor implementation session

**Accept V1 as conditional engineering. Preserve V0.5's macOS ARM64 acceptance and V1's fresh regression/tooling results. Proceed with V2 focused benchmark qualification while carrying the unfinished safety, Linux and CI gates explicitly. Public release remains unapproved.**

## V1 findings

| Area | Evidence and disposition |
|---|---|
| Archive/source | 363 files, 362 outer checksums, 133 source-map files and 132 inner checksums; complete six-commit history and three patches verified |
| Shipping boundary | Adapter, tests, root/demo manifests and locks, consumer template and benchmark source unchanged from accepted V0.5 |
| Mac Debug/Release | Each passes 28 functions in six suites, 36 invocations; final compiled inputs are identified |
| Portable demo | Fresh discovered-binary process outside repo passes all 60 TCP witnesses and concurrent/request-secret checks |
| Compiler diagnostics | Five adapter-owned Swift files pass warnings-as-errors and strict-memory-safety typechecking against identified ordinary dependency modules |
| ASan | Two full-graph attempts stopped for measured capacity, exit 125; zero adapter tests/runtime checks |
| TSan | Full graph fails before adapter tests; ordinary/module controls isolate a compiler/dependency interaction; zero race checks |
| Linux | Both native architectures unavailable; no native Linux execution |
| CI | Resource metadata and local recipes/export checked; both workflows manual-only and constant-disabled; zero jobs or uploads executed |
| Benchmarks | Scaffold unchanged, zero fixture acquisitions/timing receipts |

The included independent verifier audits source/bundle/patch identity, command-output/source-map hashes, normal native inputs, HTTP consistency and the distinctions between capacity and compiler failures. It does not rerun Swift. Retained hashes and cleanup receipts identify binaries and removed build objects; those omitted bytes cannot be independently rehashed here. Evidence integrity and the scope of recorded native execution are kept distinct.

The root lock remains SHA-256 39c1d6ce9303f163552975b79685861f0a95e165967e4413ba6c555e98faa1d6. Source maps changed during some commands as qualification docs/scripts were authored. The final audit separately binds actual Swift/manifest/lock inputs to both recorded phases. V2 measured runs must freeze the benchmark sources, model, fixtures and options for their entire run.

## What V1 closed

The recorder now discriminates Mac/Linux profiles, removes Apple overrides for Linux, records explicit wave/package/tool/source/lock identities, separates ordinary/instrumented outputs and enforces wave serialization. Five local tooling checks exercised its contracts. Synthetic Linux profile tests remain local tooling checks.

The HTTP harness accepts explicit binary/output/source paths and verifies an actual SwiftPM discovery receipt. Mac regression retained exact numeric/scalar-key semantics, schema/operational distinctions, finite independent stage meters, fixed safe errors/logs and 16 simultaneous successes plus independent failure. Cancellation retained the precise empty-500/zero-length/close HTTP/1.1 fallback and 512-element checkpoint; EOF retained a separate transport classification. No general disconnect or HTTP/2/3 behavior is inferred.

Warnings and strict-memory success covers the five adapter files only. It is not a full-graph memory-safety proof or sanitizer execution. No upstream or foreign-language implementation source was admitted under that claim.

## What remains open

ASan first stopped below the active 500 MB floor. A justified alternative disabled optional indexing and reduced compiler fanout; it also capacity-stopped. These are infrastructure outcomes rather than findings in the adapter. More unchanged attempts on the same constrained storage will not close this gate.

TSan is a different failure. Swift Collections 1.6.0 at a0cb0954ecb21e4e31b0070e6ed5674e8556685a fails the full graph's module emission with a RigidArray SubrangeConsumer lifetime diagnostic. Ordinary replay exits 0; thread-instrumented replay reproduces the original diagnostic with exit 1. A separate one-package TSan build reaches an LLVM Invalid-bitcast failure. Keep these two diagnostics separate. Neither is an adapter race or a TSan runtime pass. The report remains an unsubmitted local draft.

The supplied host probes and maintainer-availability record establish no supplied native Linux host: Docker CLI is present, but its daemon socket/application and other usable local runtimes were absent. Image registry metadata is not a running Linux environment. Keep both native architectures not-run until a host exists.

CI configuration/resources have stronger documentation, but jobs are disabled and unexecuted. Do not enable or dispatch them as part of V2. A runner label, valid YAML, image manifest or export test is not a clean-runner pass.

## Sequencing decision

V1's full safety/portability programme is incomplete. V2 can still qualify the small independent benchmark package, which depends on Swift-JSON and benchmark-only swift-yyjson rather than Vapor's full server graph. This is a scoped change in execution order to make useful progress on the available host; it does not waive V1 or upgrade support/release claims.

Keep OPEN_QUALIFICATION_GATES.md and an executed carry-forward ledger in the next return. Revisit ASan only after a material measured capacity/host change; revisit TSan only under a separately reviewed changed toolchain/dependency variable. No unchanged safety retry, host reprovisioning loop or repeated full Vapor build is required in V2. Shared shipping source must remain unchanged unless a critical defect is discovered and explicitly handled.

## Baseline and scope

| Item | Frozen identity |
|---|---|
| V1 HEAD | bd3434734590616fe59af78b8fca0389fd17418e |
| V1 tree | 2ca68df1f7861e023eaac44fcb1c64bfa7ce6c27 |
| Accepted V0.5 | 1f6bd787680e843e853cf44283dafdbf640ff74a |
| Swift-JSON 1.5.1 | 0dc4e1991e8320edcbc666d4f5bac1b13e181b01 |
| Vapor 5.0.0-beta.4 | 88754c79b3bb298e2ff2765b092691aae8c757b1 |
| Benchmark-only swift-yyjson 0.6.0 | ecccc733f4817f483f79db348f34237c39a6bcce |

Prefer codex/v2-focused-benchmark from V1; inspect later maintainer work without resets/overwrites. Preserve main and prior branches. Keep one JSONVapor product, both shipping pins, root lock, macOS 27 and engine/adapter boundaries. No upstream patch, deployment relaxation, NewCodable integration, Collections, loader, streaming or EngineBench expansion.

## V2 gates

| Gate | Work | Exit evidence |
|---|---|---|
| G0 | Preserve baseline; inspect capacity and isolated benchmark graph | Source/ref/lock identities, feasible bounded build plan, exact peer revisions |
| G1 | Compile peers and verify fixtures | Genuine benchmark lock, public peer API witness, explicit acquisition and offline tamper/missing rejection |
| G2 | Qualify comparable work and result consumption | B1 DOM/value and B2 typed lanes, equality/eligibility matrix, declared model coverage, observable full result checksums |
| G3 | Collect controlled Release measurements when feasible | Frozen inputs, quiet-host evidence, balanced order, raw samples/warmups/rounds and declared summaries |
| G4 | Audit report and continuing gates | Supported comparison interpretation, no invented historical reproduction, unchanged V1 blocker ledger |
| G5 | Freeze and return | Source/bundle/patch, genuine locks, fixture/model/peer identities, correctness/raw result evidence and disposition |

BENCHMARK_CONTRACT.md is binding. Timing is downstream of compilation, verified bytes, semantic gates and observable consumption. Original fixtures may be acquired explicitly with pinned identity checks; timed runs must not fetch. Do not invent YYJSON/NewCodable APIs or use unreleased Swift-JSON. The benchmark lock is independent of the unchanged shipping lock.

A local real-twitter typed model is valuable even if the historical maintainer model cannot be located. Describe the actual model/field coverage and call it a local workload. A claim to reproduce the prior comparison needs the original model, options and work boundary pinned and matched. Different hardware/compiler versions must be disclosed; no promise to reproduce exact historical timings.

If the benchmark cannot fit safely, return capacity-blocked with completed source/fixture/harness work and no timings. If it builds and correctness passes but the host is busy, return CONDITIONAL with a runnable frozen harness and measurement not-run. Do not stop other projects or wait indefinitely for quiet. GO for V2 requires eligible shared-fixture peer comparisons, genuine matched model correctness, observable consumed outputs and controlled Release samples with honest exclusions. It is benchmark qualification on that host, not a platform/safety/release approval.

## Return

Return Swift-JSON-Vapor-V2-Return-YYYY-MM-DD.zip with source/bundle/cumulative and V2 patches, unchanged shipping and genuine benchmark locks, exact peer checkout states, fixture manifest and acquisition provenance, model/field coverage, correctness/eligibility matrix, binary/source/option identities, raw warmup/sample/order records and summary method, host/load/capacity receipts, supported conclusions and open V1 gates. Preserve failures and all not-run/incompatible rows. Keep large fixture/cache/build bytes outside the return unless deliberately justified; their immutable acquisition recipe and byte hashes must suffice for reproduction. No remote writes, tags, publish, CI enablement/dispatch, issue/PR or outreach.
