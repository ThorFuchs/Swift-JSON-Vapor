# Platform evidence — 2026-10-18

| Platform/check | Actual result | Evidence/limitation |
|---|---|---|
| macOS 27.0 ARM64, Xcode 27.2, Swift 6.4, SDK 27.2 | Preflight passed | `LOGS/g0-environment-native.*`; Apple M1 Max, 32 GiB, 10 logical CPUs |
| Root SwiftPM graph | Blocked | 240-second timeout; no root lock |
| Minimal JSON-only graph | Passed resolution only | 2.382 seconds; released 1.5.1; no native adapter test |
| Minimal Vapor-only graph | Blocked | 180-second timeout with warm cache |
| Minimal combined graph, no prefetch | Blocked | 300-second timeout with warm cache |
| macOS Debug / Release build and tests | Not-run | G0 stop rule |
| External public consumer and actual TCP demo | Not-run | G0 stop rule |
| ASan / TSan | Not-run, separately | G0 stop rule; no sanitizer/compiler failure was encountered or suppressed |
| Warnings-as-errors / strict-memory build | Not-run | G0 stop rule |
| Ubuntu 24.04 x86_64 / official Swift 6.4 | Not-run | No reachable Linux runtime; Docker client installed, daemon socket absent |
| Ubuntu 24.04 ARM64 / official Swift 6.4 | Not-run | No reachable Linux runtime; no architecture extrapolation |
| macOS 26.2 | Not-run / dependency deployment blocked | Manifest remains macOS 27; no Swift-JSON deployment audit performed |
| WASI HTTP / Android | Out of scope, not-run | No Vapor hosting support claimed |

The first sandboxed preflight could not read hardware metadata or complete SDK-version lookup; explicit Xcode SDK selection and the native retry succeeded. The first sandboxed resolver failed at nested `sandbox-exec`, before graph qualification. Those failures are retained separately from the actual native resolution timeouts. Installed compiler binaries were identified as Mach-O ARM64 executables.

Linux runner plan, unexecuted: provision separate real Ubuntu 24.04 x86_64 and ARM64 hosts with the official Swift 6.4 runtime; record OS, CPU, compiler and image digest; run G0 resolve, Debug/Release, independent consumer and live HTTP serially; then independent ASan and relevant TSan. Preserve each architecture's source and lock identity. No image provisioning or hosted CI execution occurred here.

Existing CI remains an unqualified proposal. The macOS `xcode-27` label is not established here as an available GitHub-hosted runner; Linux image/action pins were not remotely verified. G6 CI hardening must be completed before accepting untrusted PR execution. No secrets, self-hosted jobs or publication were authorized or executed in this session.
