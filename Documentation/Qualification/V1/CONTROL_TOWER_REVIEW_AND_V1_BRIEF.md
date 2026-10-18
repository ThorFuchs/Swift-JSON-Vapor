# Swift JSON Vapor V0.5 review and V1 briefing

18 October 2026 · For Thorsten Fuchs and the existing Swift-JSON-Vapor Codex session

**Accept V0.5 for native engineering on the recorded macOS 27 ARM64 host. The graph blocker is closed for that profile. Authorize V1 to qualify portability, safety and reproducibility while preserving the small opt-in adapter. Public release remains a separate decision.**

## What passed

| Area | V0.5 evidence | Review disposition |
|---|---|---|
| Archive | 247 files, CRC pass, 246 outer checksums | Verified |
| Source | 94 source-map files; 93 inner checksums | Matches bundle checkout |
| Git | Complete five-commit history; both cumulative and V0.5 patches match | Preserve returned HEAD |
| Root graph | 31 normally generated pins, successful repeat, recorded clean checkout heads | Accept profile-specific resolution |
| Debug and Release | Each passes 28 test functions in six suites, 36 invocations including parameter vectors | Accept executed native suites |
| Public consumer | Separate package, no @testable, successful compile and run | Accept public API witness |
| Demo | Separate graph, built and run outside repository | Accept executable integration witness |
| HTTP | 60 final TCP witnesses, 16 concurrent successes plus independent failure and per-call context checks | Accept exercised HTTP/1.1 behavior |
| Safety/platforms | Linux, ASan, TSan, dedicated warnings/memory lanes and CI execution absent | Continue in V1 |
| Benchmarks | No fixtures or timings | Continue as V2 after qualification |

The independent verifier in this packet checks the archive, all source hashes, bundle identity and patches, retained command output hashes/source maps, final compilation inputs, package-lock/checkouts receipts, and HTTP/server-log consistency. Source inspection agrees with the important failure and cancellation assertions. These checks inspect supplied native evidence; no Swift compiler is installed in the review environment. Native executable bytes are excluded from the return, so their recorded hashes cannot be independently recomputed here.

## Recovery and implementation changes

The installed Swift 6.4 release-toolchain entry point, paired with Xcode 27.2 swiftc, SDK and manifest/plugin libraries, resolved Vapor-only in 142.785 seconds, the root in 58.235 seconds and a root repeat in 7.331 seconds. These are operational elapsed times with recorded cache provenance and host overlap, not parser or clean-cache performance results. The PM child reports Swift 6.4.0-dev; preserve that actual string alongside the release-install identity.

The adapter's public API and root manifest remain unchanged. The shipping code gained an explicit HTTPTypes import to make HTTPFields visible, plus a schema-initializer comment clarifying separate default source/admission meters. The starter macro expression was rewritten without weakening its assertion. New tests, the public consumer and an expanded host demo supplied the qualification work. No upstream source, direct pin or deployment target changed.

The native-Swift claim is now scoped accurately. Swift-JSON and the adapter are native Swift; the actual server link includes foreign-language support targets owned by Vapor's transitive graph. YYJSON and NewCodable remain outside shipping reachability. Shim names do not establish support for the named OS.

## Failure, exactness and cancellation assessment

Exact large/decimal/exponent values and scalar-distinct Unicode keys survive direct paths, with mathematical normalization allowed for negative zero. Codable remains an explicit projection with range, float, key-collision, date/data and userInfo behavior tested. Failed and cancelled encoding preserve caller body and headers. Successful body append matches the pinned Vapor coder witness.

Schema semantic rejection, unresolved/required-vocabulary preparation errors, nonproductive references, quota/configuration failures and separate resource stages have distinct assertions. The source convenience initializer uses default parser/document-admission limits; requested options govern compile/evaluate. This boundary is documented and exercised without introducing a cumulative meter.

The host error policy tests fixed syntax 400, client input/body 413, semantic 422 and separate operational failures, with sentinel checks in public errors and captured logs. Those fixtures support the exercised policy; they do not establish production-wide security or the behavior of arbitrary application middleware.

The first TCP cancellation test expected a delivered 503 and failed. The retained pinned swift-http-server source explains the observed HTTP/1.1 empty-500/connection-close fallback. The final tests accept that precise terminal shape, a delivered safe host 503 or terminal disconnect, and reject success, timeout or arbitrary payload. Both final observed cancellations were empty 500 with Content-Length 0 and close, with two cancelled log classifications and a 512-element owned-work checkpoint. The incomplete-body witness closed without response and retained a distinct transport category. This is a justified correction to the expected wire behavior, not evidence that disconnect always cancels underlying work. HTTP/2/3 and arbitrary disconnect-to-cancellation behavior remain unqualified.

## Baseline to preserve

| Item | Identity |
|---|---|
| Accepted V0.5 HEAD | 1f6bd787680e843e853cf44283dafdbf640ff74a |
| Tree | b845c19a726ce420c7457e3638ff0b5471ef9cd2 |
| Root lock SHA-256 | 39c1d6ce9303f163552975b79685861f0a95e165967e4413ba6c555e98faa1d6 |
| Swift-JSON 1.5.1 | 0dc4e1991e8320edcbc666d4f5bac1b13e181b01 |
| Vapor 5.0.0-beta.4 | 88754c79b3bb298e2ff2765b092691aae8c757b1 |
| Last recorded main/origin main | 27d1b689ee3dab95c64eefb0faa32d29c5441c58 |

Create codex/v1-portability-safety from the accepted return, or inspect intervening maintainer work before carrying it forward. Preserve refs and worktree edits; do not reset main. Keep both direct pins, macOS 27, one JSONVapor shipping product and benchmark isolation. Any transitive graph difference on another platform must be identified and reviewed; do not silently update the accepted lock.

## Findings that shape V1

The qualification recorder currently requires developer_dir, sdk and pm_libraries, runs xcodebuild/xcrun probes and fixes its output under V0_5. It therefore needs a real Linux profile rather than placeholders for Apple paths. The HTTP harness hardcodes a macOS Products/Debug binary path and wave directory. Generalize those tools before qualifying Linux.

The final native audit recorded only 898,940,928 bytes free. That is a concrete capacity constraint for new instrumented graphs. Begin with an inventory and controlled cleanup of reproducible artifacts owned by this repository. Preserve source, locks, logs and existing successful evidence before removal; never purge shared caches or other projects.

The CI files are still bootstrap proposals: an unverified xcode-27 label, a Linux image digest not independently verified in this return, and artifact paths that do not capture the recorder's actual evidence. The Mac job invokes ambient swift instead of the successful four-role profile. Treat CI as prepared configuration until a real qualified runner executes it.

## V1 execution gates

| Gate | Work | Required evidence |
|---|---|---|
| G0 | Preserve baseline; capacity and host inventory | Source/lock/ref identities, owned-artifact sizes, cleanup receipt and viable per-lane disk plan |
| G1 | Portable qualification runner and HTTP harness | Explicit macOS/Linux profiles, correct binary discovery, configurable evidence paths, successful Mac regression |
| G2 | Native safety lanes | Full-package ASan; relevant TSan; supported warnings/strict-memory diagnostics, each separate |
| G3 | Linux x86_64 and ARM64 | Independently identified real native-architecture host/VM/container, Debug/Release, public consumer, demo and TCP witnesses |
| G4 | Reproducible CI and docs | Verified resources or explicitly disabled/unqualified jobs; scoped trust, evidence capture and clean reproduction commands |
| G5 | Freeze and return | Complete source/locks/bundle/patch, executed lane/case matrix, blockers and next decision |

See SAFETY_AND_CAPACITY.md and PORTABILITY_AND_CI.md for binding detail. Independent lanes may continue after another lane is unavailable or blocked. Do not make the whole wave repeat the old G0 stop condition: native integration is already accepted. A new critical correctness/confidentiality defect must be addressed before the affected support claim proceeds.

V1 permits local tooling/docs/test fixes and minimal diagnostic-backed adapter portability fixes. Preserve the nine starter intents and all expanded V0.5 semantic cases. Run full Mac Debug/Release regression after meaningful shared tool/runtime changes; perform one final complete source/lock verification rather than repeatedly rebuilding unchanged lanes. Keep sanitizer outputs separate from ordinary optimized objects.

Starting an already installed local container runtime and creating isolated task-owned containers/volumes is within the local engineering scope where available. Do not create paid cloud resources, change system-wide configuration or write remotely. A translated amd64 container on ARM64 is emulation evidence, not native x86_64 qualification. Label hardware, VM, container and translation separately.

Full V1 GO requires the planned Mac ASan/TSan evidence and both native Linux architecture lanes, plus corrected reproduction tooling and safe CI preparation. Use CONDITIONAL when useful work passes but a platform, sanitizer or runner is unavailable or a dependency/toolchain blocker remains; state each missing lane. Use HOLD for an open critical defect or absence of meaningful new qualification. Existing V0.5 acceptance remains scoped to its recorded host. No V1 disposition authorizes publication.

## Scope and return

Retain the focused benchmark programme as V2. Do not make timing claims, add NewCodable, implement Collections/streaming/loaders, lower Apple deployment or change upstream packages in V1. Synthetic diagnostic routes may remain clearly labeled qualification fixtures; no production-default claim is authorized. A later example-polish/release wave can separate diagnostics from the community-facing happy path.

Return Swift-JSON-Vapor-V1-Return-YYYY-MM-DD.zip with RETURN.md, source/bundle/cumulative and V1 patches, root and separate-package locks, toolchain/host/image identities, per-command before/after source and lock maps, full outputs and instrumented-test counts, HTTP wire outcomes and logs, cleanup receipts, proposed/executed cases and independent platform/safety/CI tables. Include minimal reproducers for genuine compiler/dependency failures. Draft upstream reports locally only. No push, tag, publish, issue, PR or outreach.
