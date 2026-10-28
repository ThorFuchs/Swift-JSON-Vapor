# Roadmap to RC1 — draft 1

28 October 2026 · Discussion draft · No implementation commitment or release approval yet

**Build toward a small, qualified adapter rather than a larger feature set.** The runtime is already implemented. Our critical path is a trustworthy release contract and checks, adequate native execution capacity, Linux x86_64, safety and clean reproduction. Controlled benchmark timings proceed separately.

Read alongside [the repository audit](AUDIT_2026-10-28.md) and [the draft RC1 specification](SPEC_DRAFT.md). This is our maintained product roadmap; V0–V3 remain historical evidence, not the next control-tower handoff.

## Decisions made and still needed

| Decision | State | Draft position |
|---|---|---|
| Required platforms | Owner confirmed | macOS ARM64 and native Linux x86_64 |
| Linux ARM64 | Owner confirmed | Deferred and unqualified for RC1 |
| Comparative timings | Owner confirmed | Separate track; no unsupported performance claims |
| Feature boundary | Proposed | Finish the implemented exact/typed/offline-schema product; no new framework features |
| Dependency baseline | Proposed | Keep current exact pins and tool roles; review any rebaseline explicitly |
| Safety policy | Open | Agree the ASan matrix and whether a narrowly documented upstream/compiler TSan exception can permit RC1 |
| Candidate identity | Open | Proposed `0.1.0-rc.1`, tested against the named Vapor beta baseline |
| Disclosure/publication | Open | Owner supplies disclosure route and later authorizes any remote/release operation |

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

No honest calendar commitment is possible until host/storage access and the TSan policy are resolved. The first implementation batch, once we agree this roadmap, should adopt the current contract, close the strict HTTP-oracle gap, and prepare viable Mac/Linux x86_64 execution. It should not add product features or chase benchmark charts.

## Suggested next discussion

The two remaining choices with the largest effect are whether to keep the existing Vapor-beta baseline for this RC and what safety evidence/exception policy we require for TSan. With those agreed, we can turn Milestones 0–2 into the first committed implementation batch.
