# RC1 decision log

> The Swift-JSON 1.7.0 dependency decision below was superseded by the owner-approved [1.9.0 rebaseline](../../../Docs/ADR/0002-swift-json-1.9.0.md) on 11 November 2026. Other decisions remain in force.

Owner-confirmed decisions from the roadmap discussion. Confirmation of a policy is distinct from satisfying its checks, granting a specific exception or approving publication. Other specification proposals remain drafts.

## RC1-D01 — Required platforms

**Confirmed 28 October 2026.** Require native macOS ARM64 and Linux x86_64 qualification for RC1. Defer Linux ARM64 and keep it explicitly unqualified. No platform pass is granted by this scope decision.

## RC1-D02 — Comparative benchmark timings

**Confirmed 28 October 2026.** Keep controlled peer timings as a separate evidence track. They do not block RC1 when no performance claims are made. Actual timing publication still requires the correctness, qualification and raw-to-summary evidence contract.

## RC1-D03 — TSan release policy

**Confirmed 28 October 2026.** Pursue a genuine TSan runtime pass. Permit a narrowly reviewed RC1 exception only for a proven external compiler blocker.

A particular exception requires:

- An isolated reproducer and ordinary-build controls demonstrating the external blocker.
- All other agreed RC1 requirements passing.
- Clear disclosure that TSan runtime checks remain unqualified, with remaining risk explicit.
- Separate, explicit owner acceptance of that particular exception before RC1 approval.

An actual race finding blocks RC1 pending resolution. The existing compiler blocker has not received a waiver. Capacity/host unavailability is not a compiler exception, and no lane may be relabeled passed. Reassess any accepted exception before a stable release. This decision does not authorize unchanged blocked retries, tool/pin changes, upstream work or publication.

## RC1-D04 — ASan coverage matrix

**Confirmed 28 October 2026.** Require the full shipping test suite under ASan on both macOS ARM64 and native Linux x86_64, plus an instrumented demo and live TCP witnesses on at least one of those required platforms.

Each lane must identify its instrumented binary/runtime and retain actual execution results separately. An ordinary test or HTTP pass does not substitute for ASan execution. An unresolved memory-safety finding blocks RC1; inadequate capacity leaves the requirement open. This decision grants no ASan exception and does not extend the narrowly reviewed TSan compiler-blocker policy to ASan.

The matrix is an agreed requirement, not evidence of completion or authorization to repeat unchanged capacity-blocked work.

## RC1-D05 — Dependency and toolchain baseline

**Confirmed 29 October 2026.** Freeze the current baseline for RC1:

- Swift-JSON **1.5.1** and Vapor **5.0.0-beta.4**, retaining their exact pins.
- Swift **6.4**, preserving the recorded Mac tool-role profile; native Linux tools still require independent identification and qualification.
- macOS **27** deployment.
- Existing benchmark-only swift-yyjson **0.6.0** pin and the independent Tools package boundary.

Keep the genuine reference locks. A fresh public consumer still resolves and records its own graph. RC1 compatibility wording must identify the named Vapor beta and actually qualified platforms, without claiming compatibility with all Vapor 5 releases or asserting these are the latest available versions.

Any dependency/toolchain rebaseline requires a separate explicit compatibility decision and affected checks to be rerun. The TSan exception policy does not authorize an incidental pin/tool change. This decision changes no manifest, lock, installed tool, deployment setting or qualification status.

## RC1-D06 — Feature freeze

**Confirmed 29 October 2026.** Freeze RC1 around the implemented exact JSON request/response paths, opt-in typed Codable integration and reusable offline schema validation.

Allow defect fixes, verification improvements, documentation, qualification work and contract clarifications needed to qualify that product. Any necessary public API change still requires focused review and affected requalification; this is not permission to expand the feature set.

Defer Content Collections, streaming, external schema-loading APIs, NewCodable integration, a combined end-to-end resource budget and other new framework capabilities beyond RC1. The agreed platform/dependency boundaries and truthful error/resource/semantics contracts remain in force. This scope decision does not mark any qualification gate passed or authorize publication.

## RC1-D07 — Candidate version identity

**Confirmed 29 October 2026.** Adopt **`0.1.0-rc.1`** as the planned first release-candidate version of this independently versioned integration. Compatibility wording must name Swift-JSON 1.5.1, Vapor 5.0.0-beta.4 and the actually qualified support matrix.

V0–V3 remain engineering/qualification milestones, separate from public versioning. Any subsequent published candidate receives a new identity, such as `0.1.0-rc.2`; an existing published candidate must not be silently replaced.

This decision does not mark qualification complete, create a tag, publish a release or authorize remote writes. The candidate remains subject to the agreed release evidence and explicit owner approval.

## RC1-D08 — Private security disclosure

**Confirmed 29 October 2026.** Use the owner-supplied address **thorfuchs@outlook.com** for private security reports. The owner approved its use in the security policy. Sensitive vulnerability details and customer data must not be posted in public issues; reproductions should use generated fixtures without secrets.

The local security policy records the address. No email was sent and no mailbox setup or deliverability test was performed. No response/resolution timeframe is promised and no external reporting facility was configured. This decision does not approve publication or establish a released security-supported version.

## RC1-D09 — Published upstream handshake and release workflow preparation

**Requested 29 October 2026; baseline adoption pending.** The owner requested synchronization with the latest published Swift-JSON and preparation of the release approval workflow. Read-only verification confirmed published 1.7.0 at `8557badef562cf2f059e964c113d4a7f60ecbe6c`. The [handshake](SWIFT_JSON_HANDSHAKE.md) records consumed public API comparison, publication provenance and the unapplied exact-pin proposal.

Automatic approval review rejected native root resolution because it interpreted the request as a compatibility handshake, with explicit approval still required to advance D05's frozen shipping pin. The three manifests were restored and all genuine locks remain unchanged. The proposed Mac tool roles also differ from the historical compiler build: installed Swift 6.4 release PM with Xcode 27.2's Swift 6.4.2 compiler, SDK and PM libraries. No new adapter native qualification ran.

The [release approval workflow](RELEASE_APPROVAL_WORKFLOW.md) and [empty approval record](RELEASE_APPROVAL_RECORD.json) are prepared for discussion. They require a concrete local candidate/evidence before owner review and explicit authorization for exact public operations. Preparing these documents does not approve their execution or supersede D05/D07 compatibility wording. The security address and all other confirmed decisions remain intact.

## RC1-D10 — Approved Swift-JSON 1.7.0 rebaseline

**Confirmed 29 October 2026.** In direct response to the explicit baseline approval question, the owner approved exact Swift-JSON **1.7.0** at `8557badef562cf2f059e964c113d4a7f60ecbe6c` across root/demo/Tools, genuine lock regeneration and affected requalification. The public-consumer template follows the same graph and resolves independently.

The approved installed Mac roles are the Swift **6.4 release package manager**, Xcode **27.2 build 27B48**'s Apple Swift **6.4.2** compiler, **SDK 27.2** and that Xcode's PM manifest/plugin libraries. This supersedes D05's Swift-JSON pin and historical Mac tool-role build for new RC1 work; D05 and old receipts remain historical. D07's compatibility wording follows the newly approved pin. Vapor **5.0.0-beta.4**, benchmark-only YYJSON **0.6.0**, macOS **27**, the feature freeze and all safety/platform requirements remain unchanged.

Approval authorizes this local rebaseline and affected checks, not qualification passes, remote writes, CI enablement/dispatch, tags or publication. The previously rejected native command may now proceed with the explicit owner authorization.

## RC1-D11 — Two-step release approval

**Confirmed 29 October 2026.** Adopt two separate owner approvals:

1. **Candidate readiness:** approve the exact candidate commit, archive/evidence hashes and qualification record after the required gates are satisfied, including any separately accepted exception allowed by the agreed policy.
2. **Public release operations:** give a separate, explicit instruction authorizing the named push, tag and publication actions for that approved candidate and destination.

Candidate readiness approval alone grants no public-operation authorization. A particular TSan exception still needs its own explicit acceptance under D03. A relevant candidate/input change requires affected requalification and approval of the new identity.

This confirms the approval model, not a candidate or release operation. The current rebaseline remains CONDITIONAL, required gates remain open, and the approval record remains pending. CI enablement/dispatch, upstream work and paid infrastructure retain their separate authorization requirements. Other workflow choices remain prepared proposals.

## RC1-D12 — Explicitly initiated RC1 release execution

**Confirmed 29 October 2026.** Adopt explicitly initiated release steps with automated verification for RC1. After the separate public-operation approval in D11, deliberately invoke only the named release operations for the approved candidate and destination, retain execution receipts and verify their results.

Defer an automatic tag/release publication job until the RC1 process has been proven and its automation separately reviewed and authorized. Verification may be automated; policy adoption does not enable CI or dispatch a remote workflow.

This confirms the execution method, not candidate readiness or permission to publish. The approval record remains pending, required gates remain open, and no push, tag or publication is authorized by this decision.

## RC1-D13 — Publication completion gate

**Confirmed 29 October 2026.** Declare publication complete only after the public tag resolves to the approved commit, published artifact checksums match the approved hashes, and a fresh external public consumer resolves the actual published URL/tag, generates its own genuine lock, builds and runs successfully. Retain the verification commands, identities and results. A failed check leaves publication verification incomplete; preserve the failure and seek the corresponding owner instruction before corrective public operations.

This adopts the gate, not a candidate or publication operation. The two approvals in D11 remain pending.

## RC1-D14 — Public documentation, repository hygiene and Pages

**Confirmed 29 October 2026.** Make complete public release-readiness documentation and repository hygiene a required RC1 gate. The owner explicitly named README.md, INDEX.md, sibling-repository documentation quality and GitHub Pages deployment, and clarified the contributor filename as CONTRIBUTING.md.

Use one canonical contributor guide in GitHub-recognized CONTRIBUTING.md. Maintain a public README, repository index, documentation hub, usage/API/error/resource/platform guides, support/security guidance, changelog, licensing/notices and contribution/review conventions. Qualification history remains available with its actual scope; it must not replace the adopter's introduction or imply unexecuted support.

Follow the sibling Swift-JSON structure with source DocC catalogs, useful public symbol comments, compiled public examples, native documentation diagnostics and an independently verified static site. RC1 acceptance requires source/commit identity, working links/assets/navigation, accessible reading and code presentation, and a reproducible documentation archive/site manifest. Hosted documentation on GitHub Pages must be verified before declaring RC1 publication complete.

Pages deployment is a public release operation covered by D11/D12: prepare and qualify locally first, then explicitly authorize the named deployment of reviewed bytes. Keep CI disabled and automatic publication deferred. Do not copy the sibling's automatic main-branch trigger or its stale development/release labels. These decisions add no shipping API, dependency, platform or qualification pass.

The measurable requirements and open work are in [PUBLIC_READINESS.md](PUBLIC_READINESS.md). Local drafts and static navigation checks do not substitute for native DocC, example execution, browser or deployed Pages evidence.

## RC1-D15 — Versioned documentation and sibling-aligned publication

**Confirmed 29 October 2026.** Adopt versioned release documentation with a current-release landing page and clearly separate development documentation. Follow the public Swift-JSON repository's native DocC qualification, compiled examples, static artifact/manifests, separate protected Pages deployment and observed release-metadata pattern, adapted to this single-product adapter and D11/D12 approval model.

Bind each release reference to its exact approved source/tag and retain its qualified archive/site identity. The current-release entry points to a verified published version; development references identify their own source commit and must not imply a release. A candidate such as `0.1.0-rc.1` is labelled prerelease, never stable. Release labels/downloads come from verified metadata for this adapter repository, separately from its Swift-JSON/Vapor dependency versions. Preserve the observed metadata as a build input; do not hardcode a stale latest-release label or infer publication from a version string.

The reviewed public Swift-JSON source at `3f73fa98c7134957f64720a3fd421ef97a2c8068` serves main-source references and links to stable/tagged archives using captured release metadata. Our versioned release routes implement the owner's additional policy; they are not claimed as existing sibling routes. Its stable-only metadata parser must not be copied unchanged for this prerelease. See [the comparison and route policy](PAGES_DEPLOYMENT.md).

RC1 deployment remains explicitly initiated after approval of concrete bytes. No automatic main deployment, workflow enablement, repository creation or publication is authorized. Site generation, native/example/browser checks, the actual destination and deployment remain open work. Any metadata refresh that changes approved payload bytes requires review/approval of the new artifact identity.

## RC1-D16 — Public support channel

**Confirmed 29 October 2026.** Use GitHub Issues for reproducible defects and ordinary non-security support once this repository is public. Private vulnerability reports continue through the owner-approved address in SECURITY.md under D08. Reports should use generated reproductions and omit customer data, credentials and sensitive vulnerability details.

During local preparation, continue using the existing maintainer discussion. Verify the actual public repository's Issues destination and availability before advertising a live support link. No general support SLA is introduced, and the private security address is not repurposed as a general support mailbox.

This adopts a channel policy only. It does not authorize repository creation, enabling remote features, opening an issue, sending a message or publishing anything. Candidate readiness and public-operation approvals remain pending.

## Next work

The release approval model, explicitly initiated execution, completion gate, public documentation requirement, version strategy and support channel are recorded. Continue concrete documentation/Pages preparation and qualification against those decisions, while preserving the open capacity, public-consumer, native Linux, sanitizer and clean-automation gates. Review exact artifacts, workflow resources and destinations when they are concrete; policy adoption grants no execution pass or public-operation approval.
