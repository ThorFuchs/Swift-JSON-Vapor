# Codex V0.5 graph recovery and native qualification

Continue the existing Swift-JSON-Vapor repo. Read CONTROL_TOWER_REVIEW_AND_BRIEF.md, SWIFTPM_RECOVERY.md, HTTP_AND_RESOURCE_CONTRACT.md and ACCEPTANCE_CASES.json, then AGENTS.md and original architecture/qualification contracts.

V0 is an audited HOLD: nine declared starter tests, zero executed, no root lock. Expected V0 HEAD is 130e145ca7d1bf784f86059d192f00a12e4e8cea; tree 977cb83b3892f96f161007fea15ec90904d6379f. Preserve current maintainer refs/work. Start codex/v0-5-graph-native-qualification from the audited return, or inspect later changes before carrying this briefing forward. Do not reset main.

Keep Swift-JSON 1.5.1 at 0dc4e1991e8320edcbc666d4f5bac1b13e181b01 and Vapor 5.0.0-beta.4 at 88754c79b3bb298e2ff2765b092691aae8c757b1. Keep macOS 27 and one JSONVapor shipping product; peers remain benchmark-only.

1. G0: record baseline/environment/space and correct the qualification runner to preserve explicit PM/compiler/SDK/manifest-library selection. Record binary/library hashes, command vectors, source and package-specific locks before/after. Keep swiftc as driver; no symlink dereference to swift-frontend.
2. G1: first test the supplied historical Swift 6.4 release PM + Xcode 27.2 compiler/SDK/manifest-library profile. Small JSON-only control, then bounded Vapor-only and real-root resolve. Verify generated root lock and every checkout. Repeat stable pin states. If necessary, allow one alternative installed Swift 6.4 PM or available real official Linux host. Still blocked: stop and return HOLD reproducer.
3. G2: full Debug/Release builds and executed suites, preserving starter assertions; fix actual API drift in small diagnostic-backed patches. Build a separate public consumer without @testable and a runnable demo outside repo root. Audit peer isolation and accurately scope native-Swift claims.
4. G3: execute proposed exactness, Codable, schema operational-error, finite-resource, userInfo/media-type isolation, confidential-error/log and cancellation cases. Exercise in-memory and live TCP endpoints with actual POST bodies. Require 16 concurrent successes plus independent failure. Keep all failure stages distinct.
5. G4: return Swift-JSON-Vapor-V0_5-Return-YYYY-MM-DD.zip with full source/bundle/patch, genuine locks, exact toolchain/command/source identities, native suite and HTTP evidence, executed-case ledger, continuing platform/safety/benchmark obligations and GO/CONDITIONAL/HOLD.

No fabricated lock, sibling lock substitution, stubs, private API shims, @unchecked Sendable, upstream edit, pin/deployment change or broad catch-to-400/422. Do not benchmark or add Collections/streaming/loaders/caches in this wave. Linux dual-architecture, sanitizers, CI verification and benchmark/release work remain tracked after V0.5. Attribute any alternative-host evidence only to that actual host.

This packet authorizes local engineering, not remote push, tag, publish, issues/PRs or outreach. Preserve failed attempts and avoid repeated unchanged resolver timeouts.
