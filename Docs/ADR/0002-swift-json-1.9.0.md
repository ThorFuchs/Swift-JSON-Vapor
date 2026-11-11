# ADR 0002: Swift-JSON 1.9.0 baseline

Status: accepted by maintainer request, 2026-11-11; compatibility qualification in progress.

Pin the shipping package and its direct example consumers to the released Swift-JSON 1.9.0, revision `f2a0d12da7028edfbcb0cb307f19a921a3a12d03`. Retain Vapor 5.0.0-beta.4, Swift 6.4 language/tool requirements and macOS 27. Upstream's lower Apple deployment minimum is not itself evidence for lowering this adapter's minimum. Benchmarks retain their separate historical baseline until independently requalified.

Prior 1.7.0 test, sanitizer, Linux, HTTP and public-consumer results remain useful historical evidence but are not passes for this new graph. Resolve genuine SwiftPM locks and execute the checks again before RC1 approval.
