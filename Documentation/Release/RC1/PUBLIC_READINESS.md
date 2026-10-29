# RC1 public documentation and repository readiness

29 October 2026 · Owner-required D14 gate · **OPEN**

This contract makes the requested quality bar measurable. Source drafts exist; no native DocC, new documentation-example execution, static-site build, browser acceptance or Pages deployment is claimed by their presence. Required engineering safety/platform gates remain separate.

## Public entry points and repository hygiene

| Surface | Acceptance evidence |
|---|---|
| README.md | Clear product/value proposition, truthful maturity/support status, exact baseline, local or actually released installation, useful examples, limits, support and license links; no broken badges or nonexistent release/site presented as available |
| CONTRIBUTING.md | One canonical guide; reproducible reports, scoped changes, explicit native/tool/docs checks, privacy, review and release authority |
| INDEX.md / documentation hub | Task-oriented navigation to public guides and current evidence; historical packets identified as historical, not the adopter's primary introduction |
| API reference | Compiler-derived public symbols for JSONVapor including extension members; useful authored summaries, parameters, returns/throws and boundary semantics; no placeholder coverage credit |
| Usage guides | Exact HTTP versus typed Codable, registration/lifecycle/context, Date/Data and model limits, offline schema admission/evaluation, independent resources, error/redaction/cancellation behavior |
| Public examples | Every Swift fence inventoried and classified as manifest fragment or independently scoped executable example; fragments checked against real manifests and every executable snippet compiled/exercised with ordinary imports |
| Support/security | Maintainer-approved real channels before public links are advertised; private vulnerability route preserved; no invented SLA or production-safety guarantee |
| Licensing/changelog | Current exact direct pins, reviewed release-graph notices and fixture attribution; accurate candidate/version/source history |
| Review and Git hygiene | Focused review template, retained refs/history, exact locks/source hashes, generated build/site/cache output ignored and excluded from source staging; immutable historical receipt bytes preserved |
| Public artifact boundaries | Website payload allowlisted; no source checkout, raw qualification logs, machine paths, private maintainer records, credentials or rejected user/schema bodies accidentally served |

`CONTRIBUTING.md` is the GitHub-discoverable contributor entry. [GitHub's contributor-guideline documentation](https://docs.github.com/en/communities/setting-up-your-project-for-healthy-contributions/setting-guidelines-for-repository-contributors) supports that convention. No second conflicting policy is maintained.

## Documentation build and site qualification

1. Record the exact source/commit, locks, approved package-manager/compiler/SDK/DocC roles, command/exit/diagnostics and capacity policy. Keep documentation build evidence separate from runtime suites.
2. Inventory authored public symbols from actual compiler graphs and check comment coverage. Review semantic usefulness; a count alone is insufficient. Build the JSONVapor catalog with unresolved links and warnings treated as failures.
3. Compile/run the public examples as an independent consumer with its own genuine lock. Exercise examples that would otherwise only compile a function definition; lifecycle-owning Application examples need a controlled cleanup policy. A Markdown/source-fence comparison alone is insufficient.
4. Produce the compiled DocC archive and static site from those qualified inputs. Record archive and file-manifest hashes, source version/commit, actual base path and required routes. Preserve native archive filenames in a transport archive rather than rewriting them for an uploader.
5. Check routes, local links, assets, navigator/search indexes, direct guide deep links and missing-route behavior. Serve under the actual project base path. Verify readable mobile/desktop layouts, keyboard navigation, focus, contrast and code overflow in a real browser. Include direct guide load → sidebar symbol → guide return; a single landing-page screenshot is insufficient.
6. Review the exact site payload and Pages job/environment/trust boundary. After the separate public-operation approval, deploy the reviewed bytes and verify the public URL's source/version, routes/assets and interactive navigation. Preserve deployment/browser/HTTP receipts and compare the payload to its approved manifest.

The [deployment preparation](PAGES_DEPLOYMENT.md) follows the official GitHub Pages build/deploy separation. Deployment is explicitly initiated for RC1 under D12; no workflow is enabled or dispatched by this contract. D15 confirms versioned release documentation, a current-release landing and clearly separate development references. Prerelease labels and observed release metadata must match this adapter's actual publication state.

## Sibling alignment and source authority

The design reference is Swift-JSON's source DocC catalogs, `Documentation/DocumentationTooling.md`, compiled consumer examples, native diagnostics and separate static-site/deployment pipeline. The released reference checkout is **1.7.0 at `8557badef562cf2f059e964c113d4a7f60ecbe6c`**. A separate local development checkout at `15aa7e432cbb7173aa94b91e32badd1ab2695068` contains older release labels; its layout is a design reference, not publication authority. No sibling source was modified or copied as an unreviewed build framework.

The adapter has one shipping library and one initial DocC catalog. It does not inherit the sibling's thirteen-catalog inventory, automatic main deployment, platform results, features or API scope.

A fresh public-source review at `3f73fa98c7134957f64720a3fd421ef97a2c8068` is retained in [the publication reference](PublicationPolicy-2026-10-29/SWIFT_JSON_PUBLICATION_REFERENCE.json). It adds the sibling's captured release-metadata strategy to the design reference. Its current main-source references differ from our owner-approved versioned release route policy; its stable-only release schema requires an explicit prerelease adaptation.

## Current ledger and next implementation

| Gate | Current state |
|---|---|
| Public entry points and five-file DocC source catalog | Prepared with scoped semantic review; final candidate-wide review remains open |
| Offline navigation/source hygiene | `Scripts/check_public_docs.py` provides a limited static check; retain its actual output |
| Native symbol/comment coverage and DocC | Passed on Mac ARM64: 30 authored public symbols across five files; real DocC with warnings as errors, zero diagnostics |
| New public documentation examples | Passed: seven executable fences in an outside-root Debug consumer; two real manifest-fragment comparisons; own verified 31-pin lock |
| Static site, route/index/asset integrity and browser acceptance | Local preview passed: 38 native routes/index entries, 130 HTTP byte identities, direct guides/sidebar/search, desktop/mobile/keyboard checks; no public deployment |
| GitHub Pages configuration, workflow and deployment | Not enabled, not dispatched, not deployed; concrete reviewed job and authorization still required |
| Version policy | Confirmed D15; actual local development preview qualified; candidate route prepared, real published metadata/current-release integration remains open |
| Public support destination | GitHub Issues confirmed by D16 for ordinary bugs/support once public; actual repository URL/availability still to verify before advertising a live link; security remains private |

The [native documentation wave](NativeDocumentation-2026-10-29/README.md) followed a material capacity change: three samples above 8.5 GB, a 6 GB full-build reserve and 2 GB active floor. It retains original failures and the real command/source/tool/lock chain. Shipping Swift changes are comments only. This closes scoped local documentation checks; it does not qualify Linux, safety, CI, release metadata or deployed Pages. Published completeness requires D13 and this documentation gate; current disposition remains CONDITIONAL.
