# Native documentation qualification — 29 October 2026

**CONDITIONAL overall; scoped Mac ARM64 documentation checks passed.** No release or public Pages deployment is approved. This wave follows the earlier handshake's capacity refusals after three actual admission samples above 8.5 GB. The full consumer build required a 6 GB start reserve and maintained a 2 GB active floor. The approved Swift/SDK/tool roles, all pins, root/demo/Tools locks and macOS 27 are unchanged.

## Executed evidence

| Check | Result | Receipt |
|---|---|---|
| Outside-root ordinary public consumer | Own normal resolve, 31 clean checked-out pins, Debug build and actual run passed | [Graph](consumer-graph.json), [build](consumer-build.json), [source freeze](consumer-source-freeze-build.json), [discovery](consumer-binary.json), [run](consumer-run.json), [output](consumer-run.log) |
| All README/DocC Swift fences | Seven executable examples with runtime assertions and cleanup passed; two real manifest-fragment comparisons | [Inventory](QualifiedInputs/Examples/PublicConsumer/DOCUMENTATION_EXAMPLES.json), [generated source](NativePublicConsumer/Sources/PublicConsumer/DocumentationExamples.swift) |
| Public API comments | All 30 authored public declarations across all five shipping files covered, including external extensions | [Coverage](DocC-2/COVERAGE.json), [real graphs](DocC-2/symbols/JSONVapor.symbols.json) |
| Native DocC | Actual selected native extractor/DocC, warnings as errors, zero diagnostics | [Native command](native-docc-final.json), [result](DocC-2/RESULT.json), [diagnostics](DocC-2/diagnostics.json) |
| Static preview | Native project-base transform; 40 HTML routes, 38 render routes and navigator entries, 199 checked HTML links/assets | [Command](static-site-manifest.json), [result](Site-4/RESULT.json) |
| Local HTTP | All 130 served payload files matched exact hashes; two missing routes returned 404 | [HTTP receipt](http-site-final.json) |
| Real local browser | Desktop 1280×720 and mobile 390×844: guides, sidebar symbol/return, quick-navigation result selection, mobile navigator, keyboard skip focus and contained code overflow | [Acceptance](browser/ACCEPTANCE.json), [desktop](browser/landing-desktop.jpg), [mobile](browser/mobile-landing.jpg), [search](browser/search-desktop.jpg) |
| Checker controls | 12 test-only tests, including missing coverage/route/asset/index, private bytes, linked file, malformed/duplicated/incomplete/corrupt archive and unsafe URL rejection | [Receipt](documentation-controls-final.json), [output](documentation-controls-final.log) |

The consumer's original exact/schema/native-Codable/response checks also ran. The documentation route example invokes a public in-memory responder; the 60 real TCP witnesses remain in the earlier handshake evidence. No new Release, sanitizer, Linux, benchmark or clean-cache result is claimed. Browser checks are scoped observations, with no warning/error messages captured; light appearance and complete assistive-technology/WCAG acceptance remain untested.

## Source and transport identities

The parent is `a5d6c3ea8aa8e8cadd9d8611e513c3c1b0ab7e3f` on `codex/rc1-swift-json-handshake`; these were uncommitted working inputs. [QualifiedInputs](QualifiedInputs/README.md) freezes the exact Markdown/examples/build scripts, root lock and shipping sources used. [Final verification](FINAL_INPUT_VERIFICATION.json) verifies current compiled inputs and proves the shipping Swift diff consists only of `///` documentation. This is not a new runtime/API implementation or an approved candidate commit.

- [Native DocC transport](DocC-2/JSONVapor-DocC.tar.gz): SHA-256 `0a35bbaaad8e3fbdfd351f3325c7119df660c6cdb590165d3a174bcfcfb75bdb`; [file manifest](DocC-2/DocC.MANIFEST.sha256).
- [Local Pages preview transport](Site-4/JSONVapor-Pages-preview.tar.gz): SHA-256 `de299b0439dfebb3a2dbafef081dc8ee1cb6851815104da6c71255bc0e69892b`; [payload manifest](Site-4/site.MANIFEST.sha256), SHA-256 `8329102234873c11f8538caea73d7451091c72b2a9b78492c8bdba031c985943`.
- [Outside consumer source and genuine lock](NativePublicConsumer/Package.resolved): SHA-256 `824a07fc91f1b780cc96aedd7978f8f6bbd7caf7c1da572d6e0df7456047bffd`. Its locator/origin identity differs from the root lock; all 31 checkout pins were independently verified.

Transport packaging preserves native filenames and verifies member bytes; no uploader-driven renaming. Extract the preview transport into a temporary directory and serve only its `site/` subtree under `/Swift-JSON-Vapor/`. Do not serve this evidence directory. The preview has 130 public files, no payload links or detected private machine paths, no live API metadata fetch and no asserted published release. A separate localhost-only alias was used for browser testing. The final strict-manifest rebuild has byte-identical payload to the browser-tested predecessor, explicitly checked and bound in the browser receipt.

## Retained failures and limits

The first static transform completed, but [its verifier rejected the template-root `/favicon.ico` URL](Site-1/RESULT.json). This DocC version left that otherwise unused root shell at `/`, while its native deep routes had the correct base. The site builder replaces only the channel-root shell with a correctly based API entry. The failed receipt remains. Browser testing also found that the landing skip target needed `tabindex="-1"`; the successor payload proved actual focus on `MAIN#content`. The first DocC transport emitted a Python gzip mode warning; the explicit mode fix was rerun in the final native command. One attempted site command was refused by the recorder's wave-serialization guard while extraction was active; no second native command started.

No upstream source, dependency, deployment or toolchain changed. Source-only warm caches were copied from verified prior checkouts; compiled products and consumer locks were not seeded. Original V1/handshake refusals, compiler reproducers and evidence bytes remain intact.

Required native Linux x86_64 remains unavailable; ARM64 is deferred. ASan/TSan remain open under their existing blockers and exception policy. CI is disabled. Tools Release/correctness refresh remains capacity-blocked and benchmark timings remain zero. Published-release metadata/current-release routing, a concrete disabled deployment recipe, final repository review and separately authorized deployed-site verification remain open.

[Executed matrix](EXECUTED_MATRIX.json) and [evidence index](INDEX.json) bind these scoped outcomes. [Documentation tooling](../../../DocumentationTooling.md) describes reproduction. The next documentation step is to prepare the strict adapter prerelease metadata input and review a concrete disabled deployment recipe/destination; this evidence grants no remote-operation authorization.
