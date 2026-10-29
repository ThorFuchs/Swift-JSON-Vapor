# Independent public consumer

This executable imports ordinary public `JSONVapor`, `JSON` and `Vapor` APIs with exact Swift-JSON **1.7.0**, Vapor **5.0.0-beta.4** and macOS **27**. It contains no `@testable`, private shim or dependency override.

For a fresh check, copy this directory outside the repository, replace only the local `.package(path:)` locator with the actual root checkout path, and generate the consumer's own genuine lock. Do not copy a root/demo/Tools lock or compiled artifacts into the consumer. Verified source-only warm caches may be disclosed separately.

Use `Scripts/qualify.py` from the root with an explicit host profile, fresh wave/labels, `--package` pointing to that external directory and an adequate reserve/active disk floor. Resolve, build, query the actual `--show-bin-path`, bind it through `Scripts/discover_executable.py`, then execute `PublicConsumer` with `--cwd` pointing to the external directory. Follow the [demo discovery recipe](../VaporServer/README.md) for the command shape, substituting the independent package path and `PublicConsumer` product. Preserve its source snapshot, lock, graph/binary identity and actual run output.

The program checks exact numeric roundtrip, public schema admission, registered integer encoding/decoding and public response status/media type/body. Its successful completion line is `PUBLIC CONSUMER PASS: exact codec, native Codable, registration, schema, public Request/Response`. An expected line in this guide is not an execution receipt.

The [current RC1 handshake](../../Documentation/Release/RC1/SWIFT_JSON_HANDSHAKE.md) records successful independent resolution and all 31 checkout identities, followed by two capacity refusals before any native build/run. Historical V0.5 execution belongs to its original 1.5.1 graph; it is not inherited by this template. Newly authored README/DocC examples still require their own synchronized compile/run qualification under [documentation tooling](../../Documentation/DocumentationTooling.md).
