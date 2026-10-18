# V1 platform, safety and CI status

This matrix supplements accepted V0.5 macOS ARM64 engineering; it grants no publication or production security approval. LOGS in the return contains fresh V1 evidence. PRESERVED contains accepted/historical results. V1-27 packaging is pending in the source ledger and finalized only by actual archive verification in the outer ledger.

| Lane | Status and actual scope |
|---|---|
| Native macOS 27 ARM64, normal Debug | Passed: 28 functions, six suites, 36 invocations; actual binary and all 94 merged test objects identified before owned output cleanup |
| Same host, normal Release | Passed independently: 28 functions, six suites, 36 invocations; separate writable outputs and binary/object identities |
| Mac separate demo / TCP | Passed: genuine separate lock, fresh build, actual SwiftPM bin-path discovery, binary hash and outside-repository process; all 60 witnesses, 16 concurrent successes plus independent failure |
| Mac public consumer | Accepted V0.5 outside-root public consumer evidence/source/lock preserved; not rerun as a new V1 lane |
| Mac warnings / strict memory | Passed: all five adapter Swift files typechecked with supported warnings-as-errors and strict-memory-safety; upstream and C implementations excluded, ordinary dependency modules identified |
| Full-package AddressSanitizer | Blocked by measured host capacity in two full-graph attempts (status 125, 500 MB floor), including supported index-store-off / one-job alternative; zero adapter tests and zero ASan runtime checks. Full failures and output hashes retained. |
| AddressSanitizer demo/TCP | Not run; no unit-only or ordinary TCP result is promoted into instrumented HTTP evidence |
| Full-package ThreadSanitizer | Blocked: actual compile error in Swift Collections 1.6.0 RigidArray SubrangeConsumer deinit; zero adapter tests/runtime race checks. Separate full graph attempted, no capacity abort |
| TSan failure isolation | Passed as diagnostic work: ordinary one-dependency build passes; TSan one-package build has distinct LLVM Invalid-bitcast failure; original module emission reproduces lifetime diagnostic only with TSan (ordinary 0 / thread 1). No adapter race inferred |
| Native Linux x86_64 host | Unavailable; maintainer confirmed no host. Distro/libc/tool execution not observed. Debug/Release, consumer/demo/TCP not-run |
| Native Linux ARM64 host | Independently unavailable; same confirmation. No inference from Mac ARM64. Debug/Release, consumer/demo/TCP not-run |
| Linux recorder profile/schema/environment handling | Local synthetic tests passed; not a native Linux profile execution or native build |
| Official CI runner/action/image metadata | Verified read-only: action commits, current hosted labels, official Swift 6.4.0-noble index and two child/config hashes. No image layer or Linux execution |
| CI preparation / evidence export | Local YAML/trust/15-command plan and failure-export logic checked; manual-only, constant-disabled. Actual job/upload/clean-runner execution not-run |
| macOS x86_64 / lower Apple deployment | Not qualified; macOS 27 manifest unchanged |
| Android / WASI HTTP | Not supported or qualified by these results |
| Benchmarks / NewCodable | V2, not-run; zero timing receipts. Original fixture acquisition/correctness gates remain outstanding; NewCodable requires independent pinned compiled adapter |
| Release / Collections / streaming / loader expansion | Not approved or performed |

Tools: installed Swift 6.4.0 release PM entry, actual PM child `Swift Package Manager - Swift 6.4.0-dev`; Xcode 27.2 compiler `Apple Swift version 6.4 (swiftlang-6.4.0.34.1 clang-2100.3.34.1)`, Xcode build 27B5019j and MacOSX27.2 SDK. Hardware is native Apple M1 Max ARM64, 32 GiB, 10 logical CPUs. Per-command tool binaries/libraries/environment/host hashes and before/after sources/locks are retained. No whole-host exclusivity, clean-cache performance or emulation-to-native claim is made.
