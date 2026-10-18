# Portable qualification tooling and CI preparation

## Recorder profiles

Extend the existing runner rather than adding another parser or runtime shim. Preserve the proven macOS four-role profile and its actual PM/compiler version strings. Add a discriminated native Linux profile with absolute package-manager/compiler paths and Linux version/runtime probes. On Linux, remove inherited DEVELOPER_DIR, SDKROOT, SWIFT_EXEC and SWIFTPM_CUSTOM_LIBS_DIR unless the explicit native profile legitimately selects a compatible value; never require placeholder Apple paths or Xcode probes.

Make evidence/wave directories explicit, preserving V0.5 receipts. Keep separate package-specific locks, source maps before/after, output hashes, exact argv/cwd, environment allowlist, image identity and owned process-group termination. Retain serialization. Guard against accidentally reusing a macOS object/module cache on Linux or mixing sanitizer outputs. Validate profile selection/rejection and path construction locally without pretending a dry-run is a native build.

Scripts/http_witness.py currently hardcodes a macOS Products/Debug binary. Accept an explicit absolute --binary plus --output directory and source root. Discover the executable through the actual SwiftPM build/bin-path query for that configuration/profile, then verify it exists and hash it. Do not guess .build/debug, retain one Mac path for Linux, or silently run the old binary. Start it outside the repository on ephemeral loopback and stop only its owned process group.

Keep all 60 V0.5 semantic/HTTP witnesses and stronger transport/cancellation assertions. Parameterize wire expectations only with actual pinned-platform evidence. In the same pinned HTTP/1.1 transport, preserve the observed empty-500/close fallback; do not accept every 5xx or timeouts. Record a genuinely different platform outcome separately. HTTP/2/3 is not part of V1.

## Linux lanes

| Lane | Valid evidence | Boundary |
|---|---|---|
| Linux x86_64 | Native x86_64 host or native-architecture VM/container, official identified Swift 6.4, build and execution | ARM-to-amd64 translation is separately labeled emulation |
| Linux ARM64 | Native ARM64 host or native-architecture VM/container, official identified Swift 6.4, build and execution | macOS ARM64 results alone do not qualify Linux |

Record host/guest/container architecture, virtualization/translation mechanism, distro and libc, Swift/PM/compiler/runtime versions, official distribution provenance, container index and selected architecture digest where used. A container's uname alone does not prove native underlying execution. Verify the supplied bootstrap image digest against its actual architecture/tool contents; it is not qualified by appearing in YAML.

Prefer the accepted root lock and force resolved versions. If a native platform genuinely needs a different transitive selection, retain the failed locked attempt and proposed diff; do not overwrite the accepted lock or silently update. Direct pins are fixed. Keep separate example/consumer graphs and verify all heads against their genuine locks.

On each available native architecture run full Debug/Release suite, public consumer and demo with actual TCP, media/key/numeric fidelity, error/log secrecy, budgets and 16-concurrent-plus-failure cases. Retain exact test counts and binary/source identity. Host unavailability is not a code failure. Run the available architecture and Mac safety lanes even if the other host is absent. Emulation can be a useful additional lane but cannot close a native-architecture gate.

## CI configuration

The current native job uses an unverified xcode-27 label, ambient swift and .build/ci artifact path. Replace that with a verified runner/toolchain recipe or keep the unverified job disabled/manual-only with explicit prerequisite checks. A custom label alone does not establish a GitHub-hosted trust boundary. Never enable fork PR code on a persistent self-hosted host or use pull_request_target to execute contributed code.

Check current official runner availability, action commit identities and official Swift distribution/image provenance before selecting them. Use read-only contents permissions, checkout without persisted credentials, pinned actions, bounded timeouts and concurrency. Keep PR and trusted manual execution boundaries explicit; no secrets or publish/tag steps.

CI must invoke the same portable recorder and harness used locally, enforce genuine package locks, and upload actual logs, source/lock maps, host/tool/image identities, test/HTTP reports and failures with an always step. Exclude caches, credentials, native build directories and unrelated filesystem content. Validate syntax/control flow locally; bind source SHA and job URL if an already authorized existing run supplies evidence.

This wave prepares repository changes locally. It does not authorize pushing workflows, dispatching a new remote run, creating runners or spending on cloud infrastructure. Distinguish configuration validated, resource provenance checked, workflow executed and independent clean-runner pass. Missing resources remain explicit; do not fabricate an external CI result.
