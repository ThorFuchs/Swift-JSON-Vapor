# Toolchain and platform contract

**Release-pin facts:** Owner-approved Swift-JSON 1.7.0 uses `swift-tools-version: 6.4`, language mode 6 and currently declares macOS 27/iOS 27. Vapor 5.0.0-beta.4 uses Swift 6.4, macOS 26.2+, and provides a Swift-native `ContentConfiguration` integration surface. JSONVapor's initial **macOS 27** manifest is therefore the intersection, not a claim that its actual code requires 27.

Linux has no deployment-version entry in SwiftPM. Upstream qualification does **not** automatically qualify the combined Vapor 5 + JSONVapor graph. RC1 requires real native Linux x86_64 build/test/HTTP witnesses. Linux ARM64 is deferred by owner decision and remains unqualified; do not extrapolate either architecture from another host. Android/Bionic, Windows, FreeBSD, musl and older Swift compilers remain unqualified until independently executed.

Swift-JSON's WASI core ports are useful for **JSON-only** composition and future Content Collections, but that is not a claim that this Vapor HTTP adapter runs under WASI. A WASI build of the JSON core cannot be counted as a JSONVapor WASI test. iOS/iPadOS applications are out of scope for this server-specific Vapor product, even though Swift-JSON itself supports mobile targets.

The [RC1 handshake](../Release/RC1/SWIFT_JSON_HANDSHAKE.md) records current exact graph/tool identities and execution; the original pending matrix below is historical V0 scope. No upstream or ordinary Mac result grants a sanitizer/Linux pass.

## Historical V0 native qualification matrix

| Target | Compile | Behavior | Safety | Release claim |
|---|---|---|---|---|
| macOS 27 / Swift 6.4 | Pending Codex | Pending HTTP | Pending sanitizer | NONE |
| Ubuntu 24.04 x86_64 / Swift 6.4 | Pending Codex | Pending HTTP | Pending sanitizer | NONE |
| Ubuntu 24.04 ARM64 / Swift 6.4 | Pending Codex | Pending HTTP | Pending sanitizer | NONE |
| macOS 26.2 | Blocked by Swift-JSON manifest | Needs separate upstream relaxation | Not run | NONE |
| WASI core JSON | Swift-JSON's separate upstream evidence | Not this repository | Not this repository | NONE as Vapor |
| Android/Bionic | Not run | Not run | Not run | NONE |

No platform support table changes simply because a manifest line is relaxed; lowering the Mac version is a controlled upstream dependency and runtime qualification separate from this project's initial sprint. Record actual compiler, SDK, OS, CPU and SwiftPM revision in every return.
