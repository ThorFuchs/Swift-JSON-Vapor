# Codex V1 portability safety and reproducibility

Continue the existing Swift-JSON-Vapor repo. Read CONTROL_TOWER_REVIEW_AND_V1_BRIEF.md, SAFETY_AND_CAPACITY.md, PORTABILITY_AND_CI.md and ACCEPTANCE_CASES.json, then AGENTS.md and the architecture contracts.

V0.5 native engineering is accepted at 1f6bd787680e843e853cf44283dafdbf640ff74a, tree b845c19a726ce420c7457e3638ff0b5471ef9cd2. Root lock SHA-256 is 39c1d6ce9303f163552975b79685861f0a95e165967e4413ba6c555e98faa1d6. The 28 functions/36 invocations and 60 TCP witnesses are scoped to macOS 27 ARM64. Preserve their source/lock chain and all maintainer refs/work. Prefer codex/v1-portability-safety; inspect later changes without resets.

Keep Swift-JSON 1.5.1 and Vapor 5.0.0-beta.4 at their accepted revisions, macOS 27 and one shipping JSONVapor product. Peers stay benchmark-only. No upstream edits or pin/deployment relaxation.

1. G0: record baseline, tools/hosts and disk capacity. The last audit had 898,940,928 bytes free. Inventory this repo's reproducible build outputs; preserve source/locks/evidence before owned-only cleanup. Record exact cleanup and capacity decisions.
2. G1: make the qualification runner support real macOS and Linux profiles and configurable wave/output paths. Linux must not require Apple SDK/library paths or inherit Apple environment overrides. Make HTTP witnesses accept an explicit discovered executable and output directory. Validate tools with the existing Mac profile and retain full semantic regression.
3. G2: run full-package ASan and relevant TSan in separate scratch paths. Record supported warnings/strict-memory flags and scoped diagnostics. Preserve complete output and actual test counts. If a dependency/compiler fails before tests, minimize it and label the affected lane blocked; no suppressions, toolchain surgery or dependency upgrade.
4. G3: independently qualify real native Linux x86_64 and ARM64 hosts/VMs/containers with official identified Swift 6.4 tools. Debug/Release, public consumer, demo and real TCP witnesses on each. Record image/child digest, architecture and virtualization/emulation. Emulated x86_64 on ARM64 is not native x86_64 evidence. An unavailable lane does not block independent Mac or other Linux work.
5. G4: repair CI proposals and reproduction docs. Verify runner/image/action identities, use safe hosted untrusted-PR execution, read-only permissions and evidence paths that capture actual logs/locks/cases. Unverified jobs stay disabled or explicitly unqualified. Prepare locally; no remote push/dispatch/publication.
6. G5: return Swift-JSON-Vapor-V1-Return-YYYY-MM-DD.zip with source/bundle/patches, genuine locks, per-lane environments and command receipts, cleanup, sanitizer/HTTP evidence, executed case/platform matrix, minimal blockers and GO/CONDITIONAL/HOLD.

Full GO requires the planned Mac ASan/TSan and both native Linux lanes plus corrected tooling/CI preparation. Missing hosts or instrumentation blockers mean CONDITIONAL with precise lane status. HOLD applies to a critical open defect or no meaningful new qualification. V0.5 acceptance remains recorded; publication remains unapproved.

Local task-owned containers and starting an already installed local runtime are within scope. Do not spend on new cloud infrastructure, modify other projects/shared caches, push, tag, publish, submit issues/PRs or contact maintainers. Preserve all failure receipts. V2 owns focused benchmarks; no timing claims, NewCodable, Collections, streaming, loaders or broad API expansion in V1.
