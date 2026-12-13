# Contributing

Thank you for helping. Bug reports, documentation fixes and focused improvements to the exact JSON, typed `Codable` or schema paths are welcome.

## Report a problem

Open a GitHub issue with:
- the package versions from `Package.resolved` (Swift-JSON, Vapor);
- your OS, architecture and `swift --version`;
- a minimal JSON body or model that reproduces the problem, and what you expected.

Keep exact number spellings and Unicode key spellings when they matter. Never include credentials or real customer data. Report security issues privately; see [SECURITY.md](SECURITY.md).

## Make a change

1. Branch from `main` and open a pull request.
2. Add or update a Swift Testing test for any behavior change.
3. Run `swift build` and `swift test`. CI runs the same on Linux and macOS.
4. Update `CHANGELOG.md` under "Unreleased".

Changes to public API, dependencies or supported platforms need a short ADR in `Documentation/Decisions/`.
