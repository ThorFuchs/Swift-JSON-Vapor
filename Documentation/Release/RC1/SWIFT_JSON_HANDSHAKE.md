# Swift-JSON publication and compatibility handshake

29 October 2026 · CONDITIONAL · Mac ordinary adapter/demo qualified; capacity-dependent work remains open

The latest published upstream release is [Swift-JSON 1.7.0](https://github.com/ThorFuchs/Swift-JSON/releases/tag/1.7.0), published on **28 October 2026 at 09:20:26 UTC**. GitHub's release API reports `draft: false` and `prerelease: false`. This supersedes the historical prepublication labels in upstream development documents; it does not supersede our adapter's agreed dependency freeze by itself.

| Identity | Verified value |
|---|---|
| Annotated tag object | `02da1a5bd857ead33f9d02129eed96d143e2abe0` |
| Release commit | `8557badef562cf2f059e964c113d4a7f60ecbe6c` |
| Source tree | `c914b8914c9130a3a07a3ed82fb41dde33c37402` |
| Published qualification asset SHA-256 | `c3926dd2efd5e9abe5519f6571125a9f5c2b5cec7ec98f86b7fd38db62ae2889` |

The published asset checksum matches the downloaded `SHA256SUMS`. This is an integrity comparison against the same publication, not an independent signature. The [release command receipt](UPSTREAM_RELEASE_RECEIPT.json), [source comparison](SWIFT_JSON_1_7_0_HANDSHAKE.json), [publication checksums](UPSTREAM_SHA256SUMS.txt) and [upstream qualification asset](Swift-JSON-1.7.0-qualification.json) retain the provenance. Upstream qualification is upstream evidence; none of its passes count as adapter execution.

## Consumed API review

Compare 1.5.1 with the exact 1.7.0 commit for the public interfaces used by `JSONVapor`: parsing, writing, value encoder/decoder, coding strategies, compiled schema, document admission, compiler and schema options. The compared parser/writer/coding/document/options files are unchanged. The schema compiler adds a package-internal overload for composition; its consumed public surface is unchanged. File hashes and the focused diff are in the source-comparison receipt.

This supports attempting compatibility qualification without an adapter API rewrite. It is source inspection, not a compile or runtime pass. Additional upstream products and composition facilities remain outside RC1. Keep the shipping graph at its two direct packages and one library product; consume only `JSON` and `JSONSchema` from Swift-JSON. Preserve exact decimal/scalar semantics, separate exact and Codable paths, public schema interfaces and distinct operational errors.

## Approved baseline and preserved proposal

The owner explicitly approved the rebaseline in D10. The root, demo, independent benchmark and public-consumer template now pin exact Swift-JSON 1.7.0. The [proposal patch](SWIFT_JSON_1_7_0_PROPOSAL.patch) is the preserved preapproval review artifact, not a patch to reapply to the upgraded tree. Genuine resolution, active identity-check updates and native checks are recorded separately. Vapor remains 5.0.0-beta.4, benchmark-only YYJSON remains 0.6.0, and macOS remains 27.

The historical Mac profile points to an Xcode-beta application that is no longer present. The [approved installed profile](MACOS_PROFILE.json) uses the installed Swift 6.4 release package manager, Xcode 27.2 build 27B48's Apple Swift 6.4.2 compiler and SDK 27.2, and that Xcode's manifest/plugin libraries. No tool was installed or upgraded. This differs from the recorded historical compiler build and was explicitly accepted in D10 and requires fresh evidence; do not treat historical Mac passes as new-profile passes.

The initial preapproval attempt was rejected by automatic review before execution. The owner then explicitly approved the exact pin/tool-role change; the genuine root resolution succeeded. Only Swift-JSON changed among the 31 root pins. The [preapproval status](HANDSHAKE_PREAPPROVAL_STATUS.json), [preapproval baseline identities](HANDSHAKE_BASELINE.json) and [current execution status](HANDSHAKE_STATUS.json) keep these stages distinct.

## Executed results and limits

[The executed-case matrix](Evidence-2026-10-29/EXECUTED_MATRIX.json) distinguishes every pass from blocked/non-executed work. [The evidence index](Evidence-2026-10-29/INDEX.json) binds raw logs, commands, tool/source maps, genuine locks and cleanup receipts.

| Lane | Result on approved Mac ARM64 profile |
|---|---|
| Root graph and lock | Passed; 31 clean checkouts; only Swift-JSON changed |
| Full Debug suite | Passed; 28 functions / 36 parameterized invocations |
| Full Release suite | Passed; 28 functions / 36 parameterized invocations |
| Adapter diagnostics | Passed; all five Swift files, warnings-as-errors and strict memory safety; ordinary modules |
| Shipping linkage | Passed; actual 90-target link list excludes YYJSON/NewCodable |
| Strict HTTP oracle controls | 37 synthetic cases passed; separate from native results |
| Separate demo / real TCP | Passed; own genuine lock, separately built Debug executable, 60 witnesses outside repository |
| Independent public consumer | Own genuine lock and 31-pin graph passed; build/run **not executed**, capacity preflight refused twice |
| Tools graph / fixtures / Twitter model audit | Passed; real two-peer lock, original pinned bytes and unchanged model audit |
| Tools Release / fresh correctness / schedule | Build capacity-aborted; no successful new binary, refreshed correctness identity or schedule |
| Measurement | Not-run; zero new native timing rows and no admission attempt |

No adapter Swift source or shipping test changed. Native test builds used `-gnone`, `-g0` and disabled indexing to reduce storage, with ordinary Debug/Release optimization modes preserved. Verified source-only warm caches were copied into separate lanes; neither compiled products nor package locks were seeded into the independent consumer. These are not clean-cache, hosted-CI or performance results.

The live TCP set includes 16 concurrent successes plus independent failure, separate context isolation checks, exact decimals/scalar keys, schema false versus operational/resource failure, bounded public errors and secret-free logs. Both cancellation routes produced the pinned empty HTTP/1.1 **500 + connection-close** fallback, with no successful JSON body. The truncated transport produced no response bytes, followed by healthy recovery. This is actual terminality evidence, not a universal 503 or protocol-independence claim.

The consumer's first build and its post-cache-reclamation retry were refused before execution by the 2,500,000,000-byte start reserve. The smaller Tools Release build started but crossed the **1,500,000,000-byte active floor** at a sampled **1,386,676,224 bytes** free; the recorder terminated its owned process group and returned **125**. This is a capacity blocker, not an API/compiler failure. Successful receipts and the failed build were retained before removing only reproducible outputs/caches; no unrelated project or maintainer source was removed. No unchanged native retry follows these capacity results.

The old 13/15 benchmark eligibility remains historical **1.5.1** evidence. Do not attach it to the new graph. The finite Canada numeric policy, original fixtures/model, peer scope and separate Tools boundary remain unchanged. NewCodable and timings stay not-run. The audit's benchmark receipt-type validation gap still needs closure before timing publication.

**Disposition: CONDITIONAL for this rebaseline; RC1 is not release-ready.** Required native Linux x86_64, ASan, TSan and clean automation remain open. Historical V1 failures/unavailable lanes are retained, not rerun or relabeled as results of the new graph/profile. Linux ARM64 remains deferred. No specific TSan exception has been accepted; CI remains disabled. Historical maintenance checks also need their missing V1 fixture/profile assumptions removed before clean release automation can be qualified.

The owner approved the baseline, not public release operations. The [approval workflow](RELEASE_APPROVAL_WORKFLOW.md) is prepared and [its approval record](RELEASE_APPROVAL_RECORD.json) remains pending. No push, tag, upstream edit, repository creation, message, CI dispatch or publication occurred.

## Remaining work and reproduction

1. The exact baseline decision is D10; active agent/compatibility guidance is updated. Preserve historical packets and their inputs.
2. Genuine root, demo, Tools and external-consumer locks are retained with recorded resolution commands. Active root graph, CI recipe lock and Tools peer checks now identify the approved inputs. Retain these exact locks; do not fabricate or substitute one package's lock for another.
3. Debug/Release, diagnostics and strict-oracle real HTTP are complete on Mac. Resume the outside-root consumer build/discovery/run only after stable capacity supports the same 2.5 GB start reserve and 1.5 GB active floor. Preserve the refusal history; choose a fresh receipt label.
4. After adequate stable capacity, rebuild Tools Release, discover the actual binary and refresh run identities, correctness, offline controls and schedule. The build here was interrupted, so do not skip those stages. Measurement stays separate and not-run without a separately admitted run.
5. Retain safety/Linux/clean-automation gates as open until actually executed under materially viable prerequisites. Do not repeat unchanged blocked lanes or infer a pass from the upstream release.

The proposed release process is in [RELEASE_APPROVAL_WORKFLOW.md](RELEASE_APPROVAL_WORKFLOW.md). Neither preparing it nor adopting a dependency authorizes remote writes, CI enablement/dispatch, tagging or publication.

Use the explicit [Mac profile](MACOS_PROFILE.json), a fresh wave/labels and the recorder as shown in the root README. Raw receipts contain the actual absolute commands and flags. The retained external consumer snapshot is [here](Evidence-2026-10-29/NativePublicConsumer/Package.swift), with its own [genuine lock](Evidence-2026-10-29/NativePublicConsumer/Package.resolved). When recreating it elsewhere, change only the root package path locator to the actual checkout, resolve normally, and record the new consumer identity. Discover executable paths with the selected SwiftPM's `--show-bin-path` and `discover_executable.py`; do not assume a Mac layout on Linux.

## Later documentation qualification — 29 October 2026

The [native documentation wave](NativeDocumentation-2026-10-29/README.md) closes this ledger's independent Mac Debug consumer build/run blocker after a materially improved capacity admission. Its own 31-pin lock, original public-consumer assertions and seven executable documentation examples passed. Native public API coverage/DocC and a local static/browser preview also passed. The original refusal receipts above stay frozen; Tools refresh, safety, native Linux, CI and public deployment remain open. This later wave changes shipping Swift comments only and preserves all pins/locks/deployment.
