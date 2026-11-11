# Roadmap to RC1 — draft 1

Draft started 28 October 2026 · Decisions updated 29 October 2026 · No implementation commitment or release approval yet

**Build toward a small, qualified adapter rather than a larger feature set.** The runtime is already implemented. Our critical path is a trustworthy release contract and checks, adequate native execution capacity, Linux x86_64, safety and clean reproduction. Controlled benchmark timings proceed separately.

Read alongside [the repository audit](AUDIT_2026-10-28.md) and [the draft RC1 specification](SPEC_DRAFT.md). This is our maintained product roadmap; V0–V3 remain historical evidence, not the next control-tower handoff.

**Progress update, 30 October 2026:** the [macOS ARM64 ASan suite and instrumented TCP demo](ASan-2026-10-30/README.md) and scoped native Linux x86_64 ASan suite have passed; the default Linux XCTest runner leak remains recorded for release review. TSan is compile-blocked on both platforms without an accepted exception. The separate [server-stack integration ledger](../../Integration/README.md) records scoped combined-host results; Content issuance and rich integration remain open. These results do not approve an RC or publication.
The [recorder maintenance controls](Recorder-2026-10-30/README.md) now use test-only profiles and bind isolated packages under excluded directories; broader clean automation remains unqualified.
The [Linux x86_64 Codespace ASan run](LinuxASan-2026-10-30/README.md) passed all 28 Swift Testing cases with ASan and leak detection, but the default command failed on a separately reproducible empty-XCTest leak. The [follow-up](LinuxNative-2026-10-30/README.md) identifies an XCTest ownership cycle and records passing Linux Debug/Release, scoped compiler diagnostics, independent consumer and 60 TCP witnesses, plus an isolated TSan compiler blocker. Exact candidate binding, release review and clean CI remain open.

## Decisions made and still needed

| Decision | State | Draft position |
|---|---|---|
| Required platforms | Owner confirmed | macOS ARM64 and native Linux x86_64 |
| Linux ARM64 | Owner confirmed | Deferred and unqualified for RC1 |
| Comparative timings | Owner confirmed | Separate track; no unsupported performance claims |
| Feature boundary | Owner confirmed | Freeze the implemented exact/typed/offline-schema product; permit defect fixes and qualification-driven clarifications, defer new framework capabilities |
| Dependency/toolchain baseline | Owner confirmed | D10 rebaseline: Swift-JSON 1.7.0, Vapor 5.0.0-beta.4, Swift 6.4 release PM / Xcode 27.2 Swift 6.4.2 profile and macOS 27; retain benchmark-only swift-yyjson 0.6.0 |
| TSan policy | Owner confirmed | Pursue a real runtime pass; allow only a separately reviewed exception for a proven external compiler blocker, never an automatic waiver |
| ASan policy | Owner confirmed | Full shipping suites on both required platforms; instrumented demo/live TCP on at least one; actual instrumentation/execution proved separately |
| Candidate identity | Owner confirmed | Planned `0.1.0-rc.1` against the frozen baseline; no tag/publication or completed qualification implied |
| Private security contact | Owner confirmed | thorfuchs@outlook.com; local security policy updated, no response/resolution timeframe promised |
| Published Swift-JSON handshake | Owner approved D10; conditional Mac qualification | Published 1.7.0 pinned with genuine locks; Mac suites/diagnostics/TCP and later independent Debug consumer passed; Tools refresh capacity-blocked, required safety/Linux/CI open |
| Release approval model | Owner confirmed D11 | Separate approval of exact candidate readiness and of named public release operations; current approval record remains pending |
| Publication execution method | Owner confirmed D12 | Explicitly initiated RC1 release steps with automated verification; automatic tag/release publication job deferred pending a proven process and separate review/authorization |
| Postpublication completion | Owner confirmed D13 | Public tag/commit and artifact hash verification plus fresh URL/tag consumer resolve/build/run before declaring publication complete |
| Public docs / repository hygiene | Owner confirmed D14 | Full public entry points, API/guides, compiled examples and native DocC; verified GitHub Pages documentation required for RC1 |
| Documentation version policy | Owner confirmed D15 | Versioned release docs, current-release landing and separate development docs; source/observed adapter release metadata kept distinct, prereleases explicitly labelled |
| Public non-security support | Owner confirmed D16 | GitHub Issues once the repository is public; verify the real destination before linking it, keep vulnerabilities on the private security route |
| Remaining publication workflow | Prepared draft | [Local candidate → exact evidence/owner review → explicit public-operation approval → publication verification](RELEASE_APPROVAL_WORKFLOW.md); no public operation authorized |

Confirmed choices and their conditions are recorded in [the decision log](DECISIONS.md). The TSan policy does not grant an exception to the existing blocker; any particular exception still needs explicit owner acceptance before RC1 approval. An actual race finding blocks RC1 pending resolution.

The requested [Swift-JSON 1.7.0 handshake](SWIFT_JSON_HANDSHAKE.md) is owner-approved by D10, superseding the earlier Swift-JSON/tool-role freeze; historical receipts do not transfer to a changed dependency or compiler build.

## Milestone 0 — Agree and adopt one RC1 contract

**Purpose:** know what we are shipping and what counts as ready.

Review the specification draft, settle the remaining decisions and choose the public compatibility wording. After agreement, update the live README, platform matrix, acceptance entry point, ADR statuses, changelog and agent guidance to point to one current RC1 ledger. Preserve historical packets and their exact claims. Record the two confirmed scope changes explicitly.

**Done when:** the RC1 scope, required platforms, safety exception rules and release criteria are agreed; no contradictory active document still describes the whole repository as an unexecuted V0 scaffold.

## Milestone 1 — Make required qualification feasible

**Purpose:** remove infrastructure uncertainty before spending time on more failed builds.

Establish a measured storage budget for one full ordinary/instrumented graph plus logs and candidate headroom. Reclaim only identified repository-owned reproducible artifacts when needed, after preservation; do not depend on volatile free-space spikes or alter unrelated projects. Identify an available native Linux x86_64 execution route and the required Mac tool roles. Do not repeatedly probe the unavailable ARM64 host or rerun unchanged blocked sanitizers.

Prepare the smallest clean-runner recipes for the two required platforms. Pass active capacity/runtime guards, separate instrumentation outputs, explicit package/profile/evidence paths and exact lock/source identities. Replace required maintenance-test dependencies on vanished local V1 receipts with self-contained fixtures or explicit archived inputs. Keep historical snapshot scripts clearly scoped.

**Done when:** both native execution routes, storage reserves and tool/profile prerequisites are concrete and the prepared checks can run from a clean source checkout. CI stays disabled until its concrete configuration is separately authorized.

## Milestone 2 — Close verification and public contract gaps

**Purpose:** make the next qualification run prove the right behavior.

First strengthen the HTTP oracle: reject duplicate decoded members and nonfinite JSON, retain scalar key identity, and compare JSON kinds distinctly so booleans cannot equal numbers. Add small negative controls for the freshly reproduced duplicate-member and false-versus-zero cases, plus the relevant malformed/Unicode/number boundaries. These are harness tests, not new HTTP passes.

Review the existing public API rather than expanding it. Close documentation and targeted tests for exact/typed conversion, Date/Data, metadata precedence/isolation, append/atomicity, startup registration, schema admission defaults, separate resource stages and cancellation/wire behavior. Check the demo and in-memory host policies for drift without moving host error policy into the core library. Compile the actual user-facing snippets as an ordinary public consumer.

**Done when:** no known oracle gap can hide the specified failures, the public contract is internally consistent and the API is ready to freeze. Fix any newly demonstrated shipping defect with its own reproducer; do not invent features to fill a roadmap.

## Milestone 3 — Qualify Mac ARM64 and Linux x86_64

**Purpose:** prove the product on every platform we intend to support.

For each required native target, resolve/verify the named graph and run full Debug and Release suites, scoped supported diagnostics, a genuine outside-root public consumer and a separately built demo from outside the repository. Execute real TCP witnesses for exact values/scalar keys, typed/context behavior, schema false/operational failures, input/output budgets, bounded public errors/log secrecy, transport failure, cancellation and healthy recovery. Include at least 16 simultaneous successes plus an independent failure.

Retain genuine root/example/consumer locks and discovered binary identities. Distinguish a locked reference graph from a fresh consumer's transitive resolution. Investigate any graph or transport difference concretely; do not force a Mac-specific wire shape onto Linux or accept arbitrary failures as equivalent. Protocol-specific cancellation must meet the agreed terminality/confidentiality contract and have its actual response shape recorded.

**Done when:** both required platforms have complete successful ordinary receipts for the candidate's relevant inputs. Linux ARM64 is listed as deferred, not inherited from another host. The old Mac results remain provenance, not the only RC1 proof.

## Milestone 4 — Close safety and clean repeatability

**Purpose:** distinguish qualified correctness from the remaining runtime risks.

Run the agreed ASan suite/HTTP matrix with confirmed instrumented binaries and active guards. Keep tests and sanitizer output separate by platform/configuration. For TSan, use a materially justified supported lane or changed prerequisite, retaining the existing compiler/dependency reproducers. A new native Linux host may offer a useful lane; it is not a promise that the compiler blocker disappears. Record actual runtime results or invoke only the exception procedure agreed in Milestone 0.

Execute the reviewed automation on clean required-platform environments after separate authorization. Verify failure export/upload behavior as well as happy-path test status. No secrets, publishing credentials or unreviewed self-hosted execution enter untrusted checks. Revalidate actual runner/tool/image resources when selecting them; old metadata checks are not execution evidence.

**Done when:** the agreed safety requirements pass, any permitted TSan exception is explicitly approved and visible, and required clean automation has executed successfully. No blocked, unavailable or unsupported lane is renamed passed.

## Milestone 5 — Freeze the RC1 candidate and make the release decision

**Purpose:** give adopters an installable, reviewable prerelease with truthful claims.

Freeze API, dependency/platform baseline and candidate identity. Update release notes, supported/unsupported matrix, limitations/error guide, security disclosure route and release-graph notices. Verify the candidate archive/source/locks against the final relevant source and commands. Exercise public consumption of that local candidate and reproduce it from a clean extraction.

Complete D14's [public-readiness gate](PUBLIC_READINESS.md): adopter-facing README, CONTRIBUTING, INDEX and documentation hub; API comments and DocC guides; compiled examples; native documentation diagnostics; static-site route/asset/navigation/accessibility checks; licensing and repository review conventions. Bind the compiled documentation and Pages payload to the candidate and review their hashes before deployment authorization. Hosted verification joins D13's postpublication completion checks. Preparing local drafts does not close this gate.

Use one current release evidence index: source/graph/tools, ordinary suites, consumer, real HTTP, safety, CI, known limitations and exceptions. Keep relevant failures and source hashes. A documentation-only change does not require rebuilding unchanged graphs; a relevant implementation/graph/tool/harness change does require the corresponding requalification. Do not carry permanent fixed test counts or a historical `CONDITIONAL` snapshot script into a generic release decision.

**Done when:** every required criterion is passed or has only the specific owner-approved exception allowed by the contract; no required platform is missing; the owner approves the exact candidate. Public repository setup, push/tag/publication and subsequent URL/tag consumer checks happen only under separate explicit instruction. Local RC1 readiness is not publication authorization.

## Separate benchmark track

This work can proceed independently when capacity and a quiet host permit, and never delays RC1 merely because no timings exist.

1. Fix the reproduced Boolean exit-status acceptance and add strict receipt-type regression cases. Exercise handshake, owned-child timeout/cleanup, contamination and publication failure paths with clearly synthetic controller tests. Keep these separate from native performance evidence.
2. Rebuild/rebind after relevant changes; rerun correctness, offline controls and schedule. Preserve original fixture/model identities, full consumption, the two exact mismatch witnesses and the finite Canada policy.
3. Make a separately authorized bounded measurement attempt. An unsuitable host yields not-run; contamination retains invalidated raw output and produces no publishable comparison. Publish numbers only with an actual successful raw/qualification/summary chain.

Do not force 15/15 eligibility, claim historical reproduction, add NewCodable without an independent compiled adapter, or infer HTTP/allocation/CPU/safety claims from wall time.

## Sequencing and working method

Critical path: **contract → viable hosts/checks → API/oracle closure → both ordinary platforms → agreed safety + clean automation → candidate freeze**. Documentation/API review and host preparation can overlap. Safety triage can proceed once a justified lane exists. Benchmark work remains separate.

Use small reviewable local changes, attach receipts to the relevant work and maintain one current ledger. We do not need another handoff packet or a new ZIP for every task. Keep the final candidate artifact reproducible and the prior evidence intact. Avoid architectural rewrites, new evidence frameworks and broad test churn without a concrete problem.

No honest calendar commitment is possible until host/storage access is resolved and the remaining product/release decisions are agreed. The first implementation batch, once we agree this roadmap, should adopt the current contract, close the strict HTTP-oracle gap, and prepare viable Mac/Linux x86_64 execution. It should not add product features or chase benchmark charts.

## Suggested next discussion

The release approval model, explicitly initiated method, completion gate, public documentation/version strategy and support channel are confirmed. [Native documentation evidence](NativeDocumentation-2026-10-29/README.md) now covers public examples, API comments, DocC and a local static/browser preview. Continue with release-metadata integration, a concrete disabled deployment recipe and review of workflow resources/destinations, alongside the remaining native-platform/safety prerequisites. Approval of any particular TSan exception remains a separate future decision.
