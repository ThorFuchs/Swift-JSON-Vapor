# Independent public consumer

The current template pins Swift-JSON **1.7.0** and Vapor **5.0.0-beta.4**. The [RC1 handshake](../../Documentation/Release/RC1/SWIFT_JSON_HANDSHAKE.md) tracks a fresh outside-root resolution/build/run; V0.5 evidence below keeps its original inputs. Use the explicit [RC1 Mac profile](../../Documentation/Release/RC1/MACOS_PROFILE.json) on this host.

This separate executable uses ordinary imports and public codec, ContentConfiguration, schema, Request and Response APIs. It has no `@testable`, private shim or dependency override. V0.5 copied it to `/private/tmp/jsonvapor-public-consumer-v05-yu6xgyrr`, changed only the root package's local path locator to an absolute path, generated its own real lock, verified all 31 checkouts, built it and executed it from that outside directory. The native snapshot, including its genuine lock and exact source hashes, is under `SRC/NativePublicConsumer` in the return ZIP. This template intentionally does not substitute a root or sibling lock.

For a new run, copy this directory outside the repository, set the local `.package(path:)` locator to this repository's absolute path, and use fresh receipt labels:

```sh
python3 Scripts/qualify.py --wave RC1 --profile Documentation/Release/RC1/MACOS_PROFILE.json --label consumer-resolve --lane consumer --package /absolute/path/to/copied-consumer -- swift package resolve
python3 Scripts/qualify.py --wave RC1 --profile Documentation/Release/RC1/MACOS_PROFILE.json --label consumer-build --lane consumer --package /absolute/path/to/copied-consumer --timeout 1200 -- swift build -c debug -j 4 --force-resolved-versions
```

Execute the produced `PublicConsumer` from the independent directory through `qualify.py --cwd /absolute/path/to/copied-consumer --package /absolute/path/to/copied-consumer --label consumer-run -- /absolute/path/to/PublicConsumer`. The selected manager's macOS build layout in V0.5 was `.qualification/V0_5/lanes/consumer/scratch/out/Products/Debug/PublicConsumer`. Other managers may use another layout; record the actual binary path and hash.

The successful output is `PUBLIC CONSUMER PASS: exact codec, native Codable, registration, schema, public Request/Response`. The response must be a mutable local value for Vapor's public `body.collect()` operation. The consumer validates exact numeric roundtrip, schema admission, registered integer encoding/decoding, and status/media type/body of a public exact response.
