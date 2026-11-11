# Changelog

## Unreleased

- Select released Swift-JSON 1.9.0 for the runtime and examples; qualification on the new graph is in progress.
- Adopt a lean ADR and CI-based development workflow, preserving prior qualification as historical evidence.

## Unreleased — RC1 preparation (2026-10-29)

- Require public README/contributor/index/support documentation, native DocC and compiled examples, repository hygiene and verified GitHub Pages documentation for RC1; source drafts and offline navigation checks do not close those gates.
- Confirm separate candidate/public-operation approvals, explicitly initiated release steps and published tag/artifact/consumer verification before publication completion.
- Adopt owner-approved exact Swift-JSON 1.7.0 with Vapor 5.0.0-beta.4; retain macOS 27, the shipping API and benchmark-only YYJSON 0.6.0.
- Identify the installed Swift 6.4 release PM / Xcode 27.2 Swift 6.4.2 profile and regenerate genuine package locks for affected qualification.
- Strengthen the HTTP witness oracle with strict JSON kinds, exact decimals, duplicate decoded-key rejection and Unicode scalar checks; retain 37 synthetic regression controls separately from native HTTP evidence.
- Prepare an explicit candidate/evidence review and public-operation approval workflow. Planned candidate identity remains `0.1.0-rc.1`; no tag or publication is authorized.

Actual native execution and open safety/Linux/CI gates are recorded in the [RC1 handshake](Documentation/Release/RC1/SWIFT_JSON_HANDSHAKE.md). Historical results remain tied to their original graph and tools.

## Unreleased — Bootstrap 0.1 (2026-10-16)

- Scaffold standalone `Swift-JSON-Vapor` repository and `JSONVapor` SwiftPM product.
- Add direct exact JSON request and response paths, opt-in Vapor Content coder, and immutable compiled schema guard.
- Add Swift Testing fixtures and a focused Vapor example application.
- Add separately isolated peer benchmark with pinned nativejson-benchmark inputs and honest NewCodable gap.
- Add architecture/security/qualification/CI/community contracts and gated Codex kickoff.

**No compiled or runtime qualification claimed; no published release.**
