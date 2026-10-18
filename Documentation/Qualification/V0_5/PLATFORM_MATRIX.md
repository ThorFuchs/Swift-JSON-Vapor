# Continuing qualification programme

V0.5 is local engineering qualification. It does not approve publication or a production security claim. The current return's command and HTTP receipts establish only the lanes marked passed in its executed matrix.

| Lane | V0.5 status | Next action |
|---|---|---|
| macOS 27 ARM64, Xcode 27.2 compiler / SDK | Debug and Release adapter suites passed | Preserve the exact profile and locks; review the native return |
| macOS 27 ARM64 public consumer and TCP demo | See executed matrix and live receipts | Reproduce using the documented independent packages |
| macOS x86_64 | Not run | Obtain a real supported host and repeat build/test/HTTP |
| Linux x86_64 | Not run; deferred | Identify an official Swift 6.4 host/image, resolve and run both configurations plus HTTP |
| Linux ARM64 | Not run; deferred | Run independently on a real ARM64 host; no inference from macOS or x86_64 |
| Address Sanitizer | Not run; deferred | Run supported native tests with explicit sanitizer/tool/runtime identities |
| Thread Sanitizer | Not run; deferred | Qualify relevant concurrency tests; retain and minimize any dependency/runtime blocker |
| Warnings and strict memory safety | Not run as dedicated lanes | Establish supported flags, record diagnostics and scope any foreign-language exclusions |
| CI runner/image/action identities | Unqualified; deferred | Verify availability and immutable identities, read-only permissions and safe untrusted-PR behavior |
| Apple deployment below macOS 27 | Not qualified | Audit pinned Swift-JSON requirements on actual target SDK/runtime before a separate decision |
| WASI HTTP hosting / Android | Not supported or qualified by this return | Core JSON portability is not server support; requires separate design and native evidence |
| Foundation / Swift-JSON / YYJSON benchmarks | Not run; deferred | Acquire original fixtures with pinned blob verification; validate at run entry, match work and host, retain raw consumed samples and rotate lane order |
| Typed real-fixture benchmark | Not implemented or run | Replace the synthetic-model reproduction assumption with a matched real-fixture model |
| Experimental NewCodable | Not run | First obtain an independently pinned, compiled public adapter; no speculative timings |
| Allocation, CPU-time or HTTP-throughput claims | Not measured | Use dedicated instruments and matched work boundaries; parser timings cannot establish these |
| Release/security review, signing, publication | Not approved or performed | Maintainer reviews engineering return and authorizes a separate release wave |
| Content Collections, streaming, loader/cache expansion | Out of scope | Separate proposal and authorization |

No fixture download, timing receipt, historical Vapor issue #3598 reproduction, new CI run, or sanitizer execution is claimed in V0.5. Benchmark peers remain exclusively in `Tools/Benchmarks`. The root and demo retain macOS 27.
