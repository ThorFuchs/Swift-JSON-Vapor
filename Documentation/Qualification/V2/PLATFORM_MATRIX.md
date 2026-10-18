# Evidence by lane

| Lane | V2 status | Scope |
|---|---|---|
| Independent Mac candidate Debug | passed | Original scaffold real public APIs compiled; not the final harness and not shipping regression |
| Final benchmark Mac Release | passed | Frozen pinned peer graph, native correctness, all three fixtures, two typed models, exact controls, six adverse cases, optimized sink calls |
| Controlled Release timing | not-run | Actual admission refused: load/contention and <1 GB reserve; zero timing rows |
| Mac shipping Debug/Release/TCP/diagnostics | accepted V1, unchanged | 28 functions / 36 invocations each, 60 TCP, scoped five-file diagnostics; zero new V2 runs |
| Public consumer | accepted V0.5, historical | No new V2 consumer run |
| Full ASan | capacity-blocked twice | Zero tests/runtime checks; no unchanged retry |
| ASan HTTP | not-run | Ordinary TCP is no substitute |
| Full TSan | compiler/dependency-blocked | Zero adapter tests/race checks; no retry or changed toolchain |
| TSan diagnostics | historical V1 | Original lifetime diagnostic and distinct LLVM bitcast retained in accepted archive |
| Native Linux x86_64 | unavailable, not-run | No supplied host, no new search/provisioning or emulation claim |
| Native Linux ARM64 | unavailable, not-run | Independent unavailable host |
| CI | disabled/unexecuted | No enablement, dispatch or upload |
| Lower Apple deployment / WASI HTTP | unqualified | macOS 27 unchanged; no WASI server claim |
| NewCodable / schema / HTTP / allocation profiler benchmarks | not-run | Outside this focused wave |

Complete accepted V1 evidence is embedded unchanged in the input packet. V1_CARRY_FORWARD.json and OPEN_QUALIFICATION_GATES.md preserve prerequisites for each next safety/platform attempt. The benchmark's native SDK CryptoKit hashing prerequisite is qualified only on this Mac; a platform lacking it fails explicitly as unqualified. No Linux portability claim follows from benchmark source compilation on Mac.
