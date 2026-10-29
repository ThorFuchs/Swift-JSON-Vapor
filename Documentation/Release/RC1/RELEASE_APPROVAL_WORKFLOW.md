# RC1 release approval workflow — prepared draft

29 October 2026 · Planned candidate `0.1.0-rc.1` · No publication approval granted

Prepare a complete local candidate, review its exact identity and evidence, then obtain explicit owner approval for the named release operations. The [decision log](DECISIONS.md) and [specification](SPEC_DRAFT.md) define the product and permitted exceptions. This workflow prepares their execution; it neither marks a gate passed nor authorizes a remote operation.

## 1. Agree the baseline

The owner approved the [Swift-JSON 1.7.0/tool-profile rebaseline](SWIFT_JSON_HANDSHAKE.md) in D10. This supersedes D05 for the Swift-JSON pin and historical Mac compiler build; affected checks must now qualify the accepted inputs. Record the accepted exact release commit, tool roles and deployment before resolving or qualifying a changed graph. A dependency upgrade does not enlarge the feature freeze.

Keep native macOS ARM64 and Linux x86_64 required. Linux ARM64 remains deferred. Comparative timings remain a separate evidence track; omit performance claims in RC1 material unless a separately qualified measurement supports them.

## 2. Build a local review candidate

Use a dedicated local topic branch and retain maintainer refs/work. Close the known HTTP-oracle gap, including type-sensitive and scalar-exact negative controls. Bring the active README, API/error/platform guides, acceptance entry point, changelog, notices and security policy into agreement with the accepted baseline. Preserve historical V0–V3 claims as historical evidence.

Qualify the following against the candidate's relevant inputs. Record passed, failed, blocked, unavailable, deferred and not-run distinctly; each executed lane needs command, exit status, host/tool identity, source/graph/harness hashes and raw output.

| Required evidence | Approval condition |
|---|---|
| Ordinary native checks | Full Debug and Release suites on Mac ARM64 and native Linux x86_64, with discovered case counts and explicit supported diagnostics |
| Independent adoption | Public consumer outside the root, genuine independent lock, ordinary public imports, plus separately built runnable demo on both required platforms |
| Real TCP behavior | Strict exact/scalar values, typed/context behavior, schema false versus operational failure, resource classification, confidentiality, cancellation/transport terminality and recovery on both platforms; at least 16 concurrent successes plus independent failure |
| ASan | Full shipping suites on both required platforms; instrumented demo and real TCP on at least one, with instrumentation/runtime identity |
| TSan | Actual relevant native runtime pass, or the specific external-compiler exception below; a detected race must be fixed |
| Repeatability | Successful clean automated runs on both required platforms with active capacity/runtime guards and retained failures; CI enablement/dispatch still needs its own prior instruction |
| Usability and graph | Compiled public examples, exact root/demo/Tools/consumer graph identities, isolated benchmark peers, release-graph notices, accurate limitations and private disclosure contact |
| Candidate extraction | Clean archive extraction, source/lock verification and successful local public adoption of the frozen candidate |

Missing Linux x86_64, insufficient ASan capacity or ordinary test failures leave RC1 unready. No timing measurements are required when no performance claim is made. No unchanged blocked sanitizer/host work should be repeated solely to fill a checklist.

For a TSan compiler exception, retain the isolated external-blocker reproducer, ordinary control, exact compiler/dependency identity and proposed risk disclosure. All other agreed requirements must pass. Obtain separate owner acceptance of that particular exception; the general D03 policy is not an acceptance. Preserve the blocked runtime status and reassess before stable release.

## 3. Freeze the review package

Create one local evidence index and distributable source archive from an identified clean candidate commit. Preserve unrelated work separately rather than folding it into the candidate. Include:

- Full commit and tree IDs, branch/status, source hashes, Git bundle and patches needed to reconstruct the work.
- Genuine root, demo and Tools locks; the independent consumer's own manifest/lock and source identities.
- Exact tool-role profiles, host architecture/OS and Linux image/tool identities, binary hashes and command receipts.
- Executed-case matrix and raw ordinary/consumer/demo/TCP/safety/clean-run output; explicit non-executed lanes, exclusions and failures.
- API/compatibility wording, release notes, notices, disclosure contact and any separately accepted exception with its scope.
- SHA-256 identities for the final archive and evidence index, stored in an external review record to avoid self-referential hashing.

Bind every reused receipt to the relevant source/graph/compiler/harness inputs. An implementation, graph or tool change invalidates affected qualification; a harness correction requires affected witnesses again. A docs-only correction does not by itself erase unchanged native evidence, but still changes the final candidate/artifact identity.

Do not claim a ZIP's own hash inside that ZIP, fabricate a lock or count a planned command as executed. Retain failures even when a later attempt succeeds. Do not attach secrets, rejected request bodies or arbitrary schema/authorization details to public material.

## 4. Review and record readiness

The owner reviews the exact candidate, evidence index, compatibility claims and exception disclosures. Fill [RELEASE_APPROVAL_RECORD.json](RELEASE_APPROVAL_RECORD.json) with verified identities and links; its initial `pending`/null values are deliberate. A filled template alone is not authorization: retain the owner's actual dated instruction as the approval evidence.

Use these dispositions consistently:

| Disposition | Meaning |
|---|---|
| GO | All required gates pass and the owner approves the exact local candidate; public operations still require the named authorization below |
| CONDITIONAL | Local engineering can continue with explicit open gates; not permission to publish RC1. At final release review, use only for a fully disclosed, specifically owner-accepted TSan compiler exception with every other requirement satisfied |
| HOLD | A blocking failure, unresolved baseline/identity problem or missing prerequisite prevents the proposed next qualification/release step |

If any relevant input changes after review, update hashes/evidence and obtain approval of the new identity. No existing published candidate may be replaced; a subsequent publication needs a new version.

## 5. Approve public operations explicitly

Request only the operations needed after the local package is concrete and reviewable. The owner's instruction must identify candidate commit, archive/index SHA-256, version, destination repository and permitted operations (for example, a specific push, creating the candidate tag and publishing named assets). Do not infer authorization for repository creation, upstream issues/patches, CI enablement/dispatch, paid infrastructure or messages to others from approval of a local candidate.

There is no remote release job enabled by this draft. Any future automation must fail closed on absent/mismatched approval, changed candidate inputs or incomplete required evidence. Review the exact workflow and pinned execution resources before separately authorizing its enablement. No release credentials are needed to prepare this local review package.

## 6. Verify an authorized publication

Only after explicit authorization, perform the named operations and retain their receipts. Verify the public tag resolves to the approved commit and published asset checksums match the approved artifacts. Then run a fresh URL/tag public consumer and retain its genuine lock and output. Record public URLs and postpublication status.

If a postpublication check fails, preserve the evidence and report the failure; do not silently move a tag or replace an asset. Any withdrawal, correction or new candidate publication requires the corresponding owner instruction.

## Current readiness

This is a prepared workflow, not an RC1 readiness claim. Baseline adoption is approved; see the handshake status and receipts for actual 1.7.0 adapter execution. Mac ordinary suites/diagnostics/demo/TCP passed, while the independent consumer build and Tools refresh are capacity-blocked. The V1 safety, native Linux x86_64 and clean automation gates remain open. Historical Mac and benchmark evidence retain their original inputs and scope. No remote writes or CI changes were performed.
