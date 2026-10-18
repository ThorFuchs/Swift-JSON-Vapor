# Evidence preservation, capacity and blockers

G0 observed clean accepted V0.5 HEAD/tree and froze a new local codex/v1-portability-safety branch. All prior maintainer branches/remotes and main are preserved; root lock and deployment/pins remain unchanged. The supplied V1 packet was verified before use; its proposed ledger is kept separate from executed V1 cases.

Before cleanup, the accepted V0.5 ZIP passed CRC and all 246 manifest hashes, including source/bundle checks already in that accepted return. A second identical ZIP, raw-evidence tar and outside-root public consumer source/lock snapshot were preserved. Actual demo/consumer binary hashes matched accepted receipts before their reproducible products were removed. LOGS/PRESERVATION.json, the outer PRESERVED material, and cleanup hash ledgers provide the exact chain.

Task-owned cleanup stages, with exact paths rather than globs in each receipt:

1. V0.5 root/example scratch/out and retained consumer native build artifact, after successful evidence preservation.
2. Completed V1 Release, Debug and ordinary demo scratch/out, after actual tests, artifact identities and required TCP witnesses. A small identified ordinary Swift module/module-map backing was retained for adapter-only diagnostics.
3. Inactive repository .build, obsolete V0 isolated cache and obsolete V0.5 Vapor-control scratch, only after checking no open files or active Git alternates referenced them. Their clean sources/heads, file hashes and any genuine locks were preserved. No system/shared cache or unrelated project was involved.
4. ASan partial output after the recorder-owned capacity stop, with full immutable failed output/maps/tools plus every removed output hash.
5. TSan partial output after preserving the real compiler failure and successful original-diagnostic isolation; every partial output hash retained.
6. Completed ordinary and blocked TSan lane-specific compiler module caches, with exact paths and hashes, to make room for one justified ASan alternative. Same-instrumentation ASan caches remained explicit.

Free space varied sharply even without heavy builds, so before/after differences are observations, not a claim that task cleanup was the sole host activity. G0 free space was 2,621,440,000 bytes. The first ASan attempt started with 1,841,401,856 free bytes, sampled 455,049,216 at the 140-second check and received only an owned-process-group SIGTERM; status 125 records capacity exhaustion, not timeout or adapter failure. Reproducible partial output was hashed before reclamation. The alternative disables supported optional IDE indexing, uses one SwiftPM job and explicit compiler -j1, retaining the full ASan suite and all checks. Exact command/capacity receipts remain the source of truth.

TSan is a separate compile-time blocker: full graph status 1, no capacity exhaustion. Swift Collections 1.6.0 revision a0cb0954ecb21e4e31b0070e6ed5674e8556685a fails in RigidArray+Consumption.swift:175 under the selected compiler. Root Debug/Release and a one-dependency ordinary build pass. Isolated module emission differs only in TSan and owned output/cache paths (ordinary 0, TSan 1, original diagnostic reproduced). The one-package full TSan build independently reaches an LLVM Invalid-bitcast error; it is retained distinctly. See Reproducers/TSanCollections and LOGS/TSAN_MODULE_REPRO, TSAN_SOURCE, g2-mac-tsan and g2-collections-*.

Linux host unavailability was confirmed directly by the maintainer. The Docker CLI was present but its socket, desktop application and usable runtime were absent. No VM/runtime download, host provisioning or paid infrastructure was attempted. Registry provenance checks are metadata only. Both native Linux architecture workloads remain not-run. No emulation was substituted.

A conditional engineering return is warranted by meaningful new portable-tool/Mac regression/TCP/diagnostic evidence with open safety/platform gates. Re-running unchanged normal suites cannot close those gates. The next host must supply measured capacity and actual native Linux/tools; any compiler or upstream/pin decision requires a separate maintainer instruction. Benchmarks remain V2.
