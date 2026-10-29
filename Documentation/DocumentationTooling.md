# Documentation tooling and qualification

Source comments and `Sources/JSONVapor/Documentation.docc` are the API documentation authority. The [native documentation wave](Release/RC1/NativeDocumentation-2026-10-29/README.md) records a real outside-root public consumer, all seven executable README/DocC examples, 30 authored public symbols, warning-free native DocC and a local static/browser preview on the approved Mac ARM64 profile. Public Pages deployment, published-release metadata and clean CI remain open.

## Source and checker controls

Run from the repository root:

```sh
python3 -B Scripts/check_public_docs.py
python3 -B Scripts/documentation_examples.py
python3 -B Scripts/test_documentation.py
```

The first command checks an explicit public-document allowlist, case-correct local file links, article references, fences and selected hygiene rules. It does not fetch external URLs or qualify compiler symbols. The second binds every README/DocC Swift fence to either a real consumer-manifest comparison or a reviewed runtime exercise. `--write` regenerates the consumer source/inventory; review the diff before compiling. The third uses clearly synthetic test-only fixtures to reject broken coverage, routes, indexes, archive inventories, unsafe URLs, private path markers and linked payload files. None of these commands alone proves native execution.

The seven executable fences have separate scopes, ordinary public imports and observable assertions. Exercises invoke function-definition examples, inspect exact route responses, check schema rejection/model roundtrip and own application shutdown on both success and failure. The route exercise uses an in-memory public responder; it is separate from the demo's real TCP evidence. Two manifest fragments are compared with `Examples/PublicConsumer/Package.swift`.

## Native consumer prerequisite

Copy `Examples/PublicConsumer` to a fresh directory outside this repository, excluding `.build`, `.swiftpm` and any lock. Change only its root `.package(path:)` locator. Resolve normally, verify its own genuine lock/checkouts, build Debug, discover the executable and run it from that outside directory. [The consumer guide](../Examples/PublicConsumer/README.md) and [demo discovery recipe](../Examples/VaporServer/README.md) describe the recorder/discovery shape. Use one explicit actual-host profile and serial SwiftPM commands, fresh receipt labels, a timeout, capacity admission and an active floor. Never reuse another machine's capacity admission as evidence.

The executed wave used a 6,000,000,000-byte start reserve for the full consumer build and a 2,000,000,000-byte active floor; three admission samples were above 8.5 GB. An incremental source freeze/discovery/run preceded DocC. The approved tool roles remain the release Swift 6.4 PM, Xcode 27.2 Swift 6.4.2 compiler/SDK and Xcode manifest/plugin libraries. Source-only cache seeding is disclosed; compiled products and locks were not seeded. These are ordinary Debug evidence, not Release, clean-cache, sanitizer or Linux results.

## Native archive and static preview

With fresh successful consumer discovery/build/run receipts, invoke the builders under `Scripts/qualify.py` with the same profile and guarded fresh labels. Replace the following receipt/output paths with your actual new wave:

```sh
python3 -B Scripts/build_documentation.py --profile Documentation/Release/RC1/MACOS_PROFILE.json --discovery .qualification/YOUR-WAVE/consumer-binary.json --consumer-receipt .qualification/YOUR-WAVE/consumer-run.json --output .qualification/YOUR-WAVE/DocC
python3 -B Scripts/build_documentation_site.py --profile Documentation/Release/RC1/MACOS_PROFILE.json --docc-result .qualification/YOUR-WAVE/DocC/RESULT.json --output .qualification/YOUR-WAVE/Site --base-path /Swift-JSON-Vapor
```

The first builder verifies matching ordinary consumer execution, log/build/binary hashes, every expected completion and current compiled shipping inputs. It runs the selected compiler's real `swift-symbolgraph-extract`, including public extensions. Coverage checks all authored public declarations across all five source files, summaries and named parameter/return/throw contracts; compiler synthesis is excluded. Native `docc convert` fails on warnings, retaining diagnostics and original graph/command identities. The resulting catalog has a file manifest and a verified deterministic tar/gzip preserving native filenames.

The second validates the exact archive inventory, tool and current source identities, then runs native static-hosting conversion. It derives guides from actual render data, checks every render route and navigator entry, local HTML links/assets and payload privacy/link rules, and packages the preview with hashes. The observed DocC template-root shell retained `/js`, `/css` and favicon URLs after transformation; the builder replaces only that unused channel-root shell with a project-correct reference entry. Native deep routes/data/indexes are preserved. The original failed check is retained.

Default output is an explicitly local `development/` preview. `--channel candidate --version 0.1.0-rc.1` prepares a local candidate route under `releases/<version>/`; this does not establish a tag or publication. No released channel, real-release metadata observer or deployment is implemented by these scripts. The source descriptor distinguishes the parent commit from dirty source-content hashes and carries `published_release_metadata: null`.

## HTTP and browser acceptance

Serve only the generated `site/` payload beneath the actual project base, never the repository or raw receipts. In the recorded run a separate local preview directory contained a single base-path alias; the packaged payload itself has no links. Check HTTP bytes against its file manifest, expected 404s, direct guide loading, guide → sidebar symbol → guide return, quick-navigation results/selection, mobile navigation, keyboard skip focus, contrast/readability and code overflow. Retain screenshots, observations and console messages against the exact payload hash. Static counts are not browser evidence; scoped browser checks are not a complete accessibility certification.

The [public-readiness contract](Release/RC1/PUBLIC_READINESS.md) and [Pages preparation](Release/RC1/PAGES_DEPLOYMENT.md) govern the remaining publication work. Preserve the qualified archive when adding real adapter prerelease metadata, requalify affected site bytes and review the concrete disabled workflow/destination. Deployment requires the separate public-operation instruction. No DocC plugin or new dependency enters the shipping manifest.
