# Contributing

Thank you for helping. Bug reports, documentation fixes and focused improvements to the exact JSON, typed `Codable` or schema paths are welcome. Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md); for questions, see [SUPPORT.md](SUPPORT.md).

## Report a problem

Open a [GitHub issue](https://github.com/ThorFuchs/Swift-JSON-Vapor/issues/new/choose); the bug report form asks for:
- the package versions from `Package.resolved` (Swift-JSON, Vapor);
- your OS, architecture and `swift --version`;
- a minimal JSON body or model that reproduces the problem, and what you expected.

Keep exact number spellings and Unicode key spellings when they matter. Never include credentials or real customer data. Report security issues privately; see [SECURITY.md](SECURITY.md).

## Make a change

1. Branch from `main` and open a pull request.
2. Add or update a Swift Testing test for any behavior change.
3. Run `swift build`, `swift test` and `Scripts/build_site.py` (website, examples and DocC; warnings are errors). CI runs the tests on Linux and builds the package and its tests on macOS.
4. Update `CHANGELOG.md` under "Unreleased".

## Releases

The major version tracks the Vapor major: `main` is Vapor 5 and releases `2.x` (`2.0.0-beta.N` while Vapor 5 is in beta), `vapor4` is Vapor 4 and releases `1.x`. Fixes that apply to both lines land on `main` first and are ported to `vapor4`. The maintainer tags releases from the line's branch, as plain SemVer tags without a `v` prefix. The steps are in [RELEASING.md](RELEASING.md).

Changes to public API, dependencies or supported platforms need a short ADR in `Documentation/Decisions/`.
