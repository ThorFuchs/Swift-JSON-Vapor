# Swift JSON Vapor V0 review and V0.5 briefing

18 October 2026 · For Thorsten Fuchs and the existing local Codex implementation session

**Accept V0 as an auditable HOLD return. The adapter remains an uncompiled bootstrap candidate. Authorize V0.5 to recover the real dependency graph, then qualify native correctness and HTTP integration with the existing released pins.**

## V0 evidence and decision

| Area | Audited result | Consequence |
|---|---|---|
| Archive | 164 files, CRC passed, 163 outer checksums verified | Internally consistent evidence archive |
| Source | 67 source-map entries and 66 inner checksums verified | Complete supplied source identified |
| Git | Self-contained three-commit history; final HEAD/tree match | Preserve the V0 return commit |
| Original import | 49 archived baseline files match initial Git source | Original scaffold recoverable |
| Runtime and tests | Unchanged from import; nine declared tests, zero executed | No native implementation acceptance |
| Published APIs | 20 retained upstream source files match their recorded hashes | Source inspection only |
| Root graph | Timeout after 240.010 seconds | No root Package.resolved |
| JSON-only graph | Exit 0 in 2.382 seconds | Resolution only; not adapter qualification |
| Vapor-only graph | Timeout after 180.010 seconds | Reproduces without adapter or Swift-JSON |
| Combined, no prefetch | Timeout after 300.017 seconds | No working graph established |
| Benchmarks | No fixtures acquired or timings run | No speed, allocation or throughput claim |

The Git-bundle checkout matches all 67 source-map entries. The cumulative source.patch equals the Git diff from import to final HEAD. The 20 indexed command receipts and retained source-identity maps were checked. The offline verifier in this packet reproduces these checks. There is no Swift compiler in this review environment; the supplied native commands were not rerun here.

The reported native host was macOS 27.0 ARM64, M1 Max, Xcode 27.2 build 27B5019j, Apple Swift 6.4 swiftlang-6.4.0.34.1, SwiftPM 6.4.2 and SDK 27.2. Earlier sandbox/cache failures and the interrupted help/plugin diagnostic are distinct from the controlled timeouts.

The last visible resolution message selected swift-service-lifecycle 2.13.0. The supplied sample shows an active, largely unsymbolicated worker. Neither proves a defective dependency, impossible constraints, an infinite loop or an internal SwiftPM cause. The stop rule was correctly applied: no stub or source-signature check was substituted for a native build.

## Reuse the successful sibling-project profile

The 16 October Swift-Liquid-Vapor O0.5 return supplies a concrete first recovery route. Its 803 outer manifest entries were verified during this review. Selected original receipts and logs are included under Reference with archive identity, hashes and original manifest membership in Evidence/REFERENCE_PROVENANCE.json.

| Historical graph command | Recorded outcome |
|---|---|
| Xcode package manager, Vapor-only | Did not finish within 480 seconds |
| Swift 6.4 release package manager plus Xcode compiler/SDK/manifest libraries, Vapor-only | Exit 0 in 86.230 seconds |
| Same selected profile, original Liquid/Vapor root | Exit 0 in 130.480 seconds |

This is a demonstrated route for another root/date, not a JSONVapor pass. Cache state, host load and the manager's internal mechanism were not fully isolated. Nevertheless, it is a stronger first step than repeating the same Xcode-only timeouts.

Select four roles explicitly: installed swift-6.4.0-RELEASE package-manager entry point; Xcode 27.2 swiftc driver; Xcode macOS 27.2 SDK; Xcode manifest/plugin libraries via SWIFTPM_CUSTOM_LIBS_DIR. The historical release PM's own PackageDescription module had a separate SDK mismatch; the explicit Xcode library selection avoided that mismatch without copying toolchain files or bypassing SDK checks.

V0's qualification runner prepends Xcode's bin directory and overwrites SDKROOT, while omitting SWIFT_EXEC and SWIFTPM_CUSTOM_LIBS_DIR from receipts. Correct its explicit profile handling and record actual child identities before using it for recovery. An absolute package-manager path prevents PATH from selecting the old manager. Keep the compiler invocation as swiftc; do not dereference its symlink to swift-frontend.

## Frozen baseline and authority

| Item | Identity |
|---|---|
| Initial import | fa916b7ef2b7f52099f6d336f09e94556d5caa9c |
| Freeze commit | 27d1b689ee3dab95c64eefb0faa32d29c5441c58 |
| V0 HEAD | 130e145ca7d1bf784f86059d192f00a12e4e8cea |
| V0 tree | 977cb83b3892f96f161007fea15ec90904d6379f |
| Swift-JSON 1.5.1 | 0dc4e1991e8320edcbc666d4f5bac1b13e181b01 |
| Vapor 5.0.0-beta.4 | 88754c79b3bb298e2ff2765b092691aae8c757b1 |
| Benchmark-only swift-yyjson 0.6.0 | ecccc733f4817f483f79db348f34237c39a6bcce |

The supplied local reflog records branch/origin activity outside the V0 agent's commands; that is observed local history, not a new GitHub-state query. Preserve current refs and maintainer changes. Prefer codex/v0-5-graph-native-qualification from the audited V0 HEAD. If the repository has advanced, inspect the relationship and carry the briefing forward without resets or overwrites. Do not force main back to the freeze merely to satisfy an old packaging assertion.

Keep macOS 27, one shipping library JSONVapor and the two released upstream pins. Keep peers in the separate benchmark package. No Collections, streaming, loader/cache expansion, upstream edit or deployment relaxation in this wave.

## V0.5 execution gates

| Gate | Work | Exit evidence |
|---|---|---|
| G0 | Preserve baseline; make tool selection and evidence explicit | Branch/source identity, binary/library identities, writable isolated paths, successful small manifest control |
| G1 | Resolve Vapor-only and the actual root using the known profile | Genuine root lock; direct pins and every checkout verified; repeat stable pin states |
| G2 | Compile the actual adapter and public surface | Debug/Release build and executed tests; independent public consumer; compiled demo |
| G3 | Qualify exactness, model/schema boundaries and HTTP | In-memory and TCP witnesses, adverse cases, 16 concurrent successes plus independent failure |
| G4 | Freeze and return | Source/bundle/patch, genuine locks, receipts, executed-case ledger and accurate remaining-platform table |

G0/G1: use fresh receipt labels and independent scratch, cache, configuration, security and module-cache paths. Record cache seeding. Serialize this wave's package commands; do not kill other projects' jobs or delete shared caches. Record observed overlap rather than claim whole-host exclusivity. Run a small JSON-only manifest control first, then normally allow 480 seconds each for Vapor-only and root. Do not repeat known Xcode-only timeouts without a changed variable. If the installed historical profile is unavailable or fails, allow at most one further controlled route using an identified installed Swift 6.4 PM or already available real official Swift 6.4 Linux host. If still blocked, return the strongest reproducer and keep downstream gates blocked.

Root success requires a normally generated root lock and verified direct revisions plus all checkout heads. Neither the JSON-only lock, a sibling lock nor a manually assembled lock can substitute. The number of packages is observed; it need not equal the sibling's 31. Repeat resolution to verify stable pin states, retaining the genuine generated root lock and source identity.

G2: run full Debug/Release builds and suites, preserving all nine starter test intents. Fix actual compiler/API drift in small patches with diagnostics. Compile a separate public consumer without @testable, exercising codec, registration, schema and response. Compile the separate demo, identify its graph, and prove it runs outside the repo root.

Correct an inherited acceptance criterion: no YYJSON/NewCodable target may be reachable from the shipping product, but no-C-anywhere is not an appropriate condition on Vapor's transitive server graph. Native Swift describes our engine/adapter implementation. Enumerate actual foreign-language transitive targets after resolution and scope README claims accordingly.

G3: execute ACCEPTANCE_CASES.json and HTTP_AND_RESOURCE_CONTRACT.md. The starter HTTP test defines an echo route but only requests exact; add actual POST requests through echo and validated. Assert exact value semantics, body/framing, statuses, media types, userInfo precedence, independent application configuration, concurrent isolation, safe public errors and captured logs. A fixed Abort reason alone does not prove logging confidentiality.

Keep false schema verdicts separate from operational throws. Add an actual quota/configuration/cancellation failure witness; the starter test's name alone does not prove that distinction. Keep each resource stage explicit: schema(source:options:) currently uses default JSONParser and JSONSchemaDocument admission limits before requested compiler/evaluation options. Test and document this boundary; fix a bypass only where a promised public limit requires it. Do not invent a cumulative end-to-end meter.

Failed typed encoding must preserve sentinel body and headers. Establish successful nonempty-body append/replacement semantics from Vapor's real contract. Cancellation must be tested before entry and during meaningful owned work using engine-supported checkpoints where available. No successful publication after cancellation; a disconnected client need not receive an invented 4xx response.

## Continuing programme after V0.5

Linux x86_64 and ARM64 remain independent real-host build/test/HTTP obligations. ASan, relevant TSan, warnings/strict-memory support, verified CI resources, benchmark evidence and release hygiene remain separate lanes. Do not infer one from another. Keep macOS 27 until the separate Swift-JSON deployment audit supports a new compatibility decision. WASI core support does not establish Vapor HTTP hosting or Android support.

The current benchmark typed lane uses a synthetic 1,024-record model, so it does not reproduce typed twitter.json measurements. Its semantic round-trip gate is useful, but future qualification must validate input hashes at run entry, retain raw samples, verify result consumption against work elimination, disclose/rotate engine order, and implement a matched real-fixture model before reproduction claims. Timing rows alone do not establish allocations, CPU time or HTTP throughput. NewCodable remains not-run until compiled and executed. No benchmarks are required for V0.5 exit.

The proposed xcode-27 runner and pinned Linux image are unqualified configurations. Verify actual availability and identities in the CI wave, using read-only permissions, pinned actions and safe untrusted-PR execution. No public performance, platform or production-security claim is accepted from plans alone.

## Return and acceptance

GO for V0.5 engineering means real-root resolution, passing Debug/Release suites, public consumer, demo and live HTTP, all material native acceptance cases satisfied, intact source/lock provenance and accurate remaining lanes. GO does not approve publication. CONDITIONAL means integration works but a material V0.5 case remains open; identify it. HOLD applies to graph/build blockage or an open critical fidelity, confidentiality or cancellation failure.

Return Swift-JSON-Vapor-V0_5-Return-YYYY-MM-DD.zip with RETURN.md, repository state, full source, cumulative patch, complete Git bundle, genuine package locks, per-command source/lock identities, exact toolchain profile, distinct suite/HTTP receipts, executed-case matrix and platform/next-action table. Preserve failures. Adapt packaging dates and expected-main handling to current reality without resetting refs. No push, tag, publish, issue, PR or outreach in this wave.
