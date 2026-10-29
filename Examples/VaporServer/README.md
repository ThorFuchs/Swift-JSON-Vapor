# Vapor 5 qualification demo

Current template pin: owner-approved Swift-JSON **1.7.0**, Vapor **5.0.0-beta.4**, macOS **27**. Fresh graph/build/TCP results are tracked in the [RC1 handshake](../../Documentation/Release/RC1/SWIFT_JSON_HANDSHAKE.md); the V0.5 paragraph below describes its original graph only.

This separate SwiftPM executable compiled and ran on macOS 27 ARM64 with Swift 6.4 and the pinned Vapor 5.0.0-beta.4 / Swift-JSON 1.5.1 graph. Its own normally generated `Package.resolved` and checkout verification are retained. V0.5's successful TCP run started the binary in a temporary directory outside this repository and recorded 60 witnesses. This is an engineering demo, with synthetic failure and cancellation routes, not a production deployment configuration.

From the repository root, with the installed tools selected in `Documentation/Qualification/V0_5/TOOLCHAIN_PROFILE.json`:

```sh
python3 Scripts/qualify.py --label demo-resolve --lane example --package Examples/VaporServer -- swift package resolve
python3 Scripts/qualify.py --label demo-build --lane example --package Examples/VaporServer --timeout 1200 -- swift build -c debug -j 4 --force-resolved-versions
python3 Scripts/qualify.py --label demo-http --lane example --package Examples/VaporServer --timeout 180 -- python3 Scripts/http_witness.py
```

Use fresh labels. The harness starts and stops only its owned process group on an ephemeral localhost port, verifies JSON values, body framing and safe errors/logs, and leaves command, binary-hash, HTTP and server-log receipts in `.qualification/V0_5`. It sends actual POST bodies and known-length/chunked overlimits, starts 16 echo requests plus an independent failure together, and checks per-call userInfo through public encoding. It tests cancellation before entry and after 512 completed native encoding calls, then independent healthy requests.

For manual inspection, run the built binary from any directory with optional `JSONVAPOR_PORT=8080`. `/health`, `/exact`, `POST /echo` and `POST /validated` are the useful happy paths. The product schema requires a string `name` and nonnegative number `price`, with no extra properties. `/exact` and `/echo` retain exact mathematical numbers and decoded Unicode scalar key identity. Number spelling, including the sign of mathematical zero, can normalize.

The demo sets Vapor's body collection limit to 16 KiB. Its host middleware deliberately logs fixed categories and never error descriptions or rejected bodies/secret headers. It maps syntax to 400, client body/parser-input budget to 413, completed schema invalidity to 422, and schema/model/configuration/output failures to server errors. The underlying library continues throwing original typed errors. See the qualification [error policy](../../Documentation/Qualification/V0_5/ERROR_POLICY.md).

The pinned HTTP/1.1 transport can replace an already-cancelled handler's 503 with an empty 500 and `Connection: close`; that exact terminal shape was observed and checked. Truncated transport input closed without a response and produced a distinct `transport` host category. Neither is a successful JSON publication. No HTTP/2, HTTP/3, client-disconnect-to-work-cancellation equivalence, Linux, sanitizer or throughput claim follows from this TCP run.
