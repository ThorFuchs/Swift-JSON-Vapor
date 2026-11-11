# Third-party notices and provenance

This repository's original code is Apache-2.0. Dependencies are resolved using SwiftPM and distributed under their own terms:

- [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON) — Apache-2.0, runtime dependency, pinned 1.9.0.
- [Vapor](https://github.com/vapor/vapor) — MIT, runtime dependency, pinned 5.0.0-beta.4.
- [swift-yyjson](https://github.com/mattt/swift-yyjson) — MIT, **benchmark only**; its own `Cyyjson` target contains a vendored C parser, not in runtime package.
- [yyjson](https://github.com/ibireme/yyjson) — MIT, benchmark peer's underlying ANSI C implementation.
- [nativejson-benchmark](https://github.com/miloyip/nativejson-benchmark) — upstream fixture data; fetched separately from pinned commit and verified, not included in distribution. Review individual fixture provenance and redistribution rules before repackaging.

No upstream project's branding is used to suggest official endorsement. Repository and branch ownership remain solely with the user until they choose to publish.
