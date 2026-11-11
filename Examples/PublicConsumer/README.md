# Independent public consumer

This executable imports ordinary public `JSONVapor`, `JSON` and `Vapor` APIs with exact Swift-JSON **1.9.0**, Vapor **5.0.0-beta.4** and macOS **27**. It contains no `@testable`, private shim or dependency override.

For a fresh check, copy this directory outside the repository, replace only the local `.package(path:)` locator with the actual root checkout path, and generate the consumer's own genuine lock. Do not copy a root/demo/Tools lock or compiled artifacts into the consumer. Verified source-only warm caches may be disclosed separately.

Use `Scripts/qualify.py` from the root with an explicit host profile, fresh wave/labels, `--package` pointing to that external directory and an adequate reserve/active disk floor. Resolve, build, query the actual `--show-bin-path`, bind it through `Scripts/discover_executable.py`, then execute `PublicConsumer` with `--cwd` pointing to the external directory. Follow the [demo discovery recipe](../VaporServer/README.md) for the command shape, substituting the independent package path and `PublicConsumer` product. Preserve its source snapshot, lock, graph/binary identity and actual run output.

The program checks exact numeric roundtrip, public schema admission, registered integer encoding/decoding and public response status/media type/body. Its successful completion line is `PUBLIC CONSUMER PASS: exact codec, native Codable, registration, schema, public Request/Response`. An expected line in this guide is not an execution receipt.

The historical 1.7.0 [native documentation wave](../../Documentation/Release/RC1/NativeDocumentation-2026-10-29/README.md) records a successful outside-root Debug build/run with its own genuine lock and 31 verified checkouts, after a materially improved capacity admission. The original checks and all seven extracted executable README/DocC examples ran, including application boot/shutdown and an in-memory exact route responder. This is separate from the earlier [handshake's capacity refusals](../../Documentation/Release/RC1/SWIFT_JSON_HANDSHAKE.md), preserved unchanged in its evidence. Historical V0.5 execution belongs to its original 1.5.1 graph.

Run `python3 -B Scripts/documentation_examples.py` from the root to check that the generated source/inventory matches all Swift fences. Review changes and use `--write` to regenerate. Two manifest fragments are compared to the actual consumer manifest; seven other fences compile into isolated functions with explicit runtime assertions and lifecycle cleanup. `PUBLIC DOCUMENTATION PASS` completes this set. Source synchronization alone is not execution; [documentation tooling](../../Documentation/DocumentationTooling.md) explains the native receipt chain.

The current 1.9.0 graph still requires an independent public-consumer run.
