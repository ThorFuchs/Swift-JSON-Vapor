# GitHub Pages deployment preparation

29 October 2026 · Design/review plan · No Pages job enabled or deployment performed

Use native DocC for the single JSONVapor reference and a small public landing/navigation layer. Keep compilation/qualification separate from deploying a reviewed static artifact. The [public-readiness contract](PUBLIC_READINESS.md) defines acceptance; the [two-step approval workflow](RELEASE_APPROVAL_WORKFLOW.md) governs actual operations.

## Artifact and identity

The approved candidate must identify its compiled documentation archive, Pages payload, file manifest, exact source commit, tool/lock identities and version/routing policy. Store their hashes in the approval record. An approval names the actual repository/environment/destination, not a guessed site URL.

Allowlist only generated public HTML, CSS, JavaScript, fonts/images, DocC data/index assets and a small public source/version descriptor. Generate a payload manifest and reject symlinks, hard links, private machine paths, credentials and source/evidence directories. Do not upload the repository root or qualification logs as the website.

The source-matched static artifact must be built and verified before the second approval. The deployment stage promotes those reviewed bytes; rebuilding different content during deployment needs renewed qualification and approval of its new identity.

## Approved documentation channels — D15

| Channel | Route model below the reviewed project base | Publication contract |
|---|---|---|
| Current-release landing | Project landing page | Link to the selected verified published release and its frozen reference; label a prerelease explicitly |
| Versioned release | `releases/<tag>/` | Exact approved source/tag, qualified DocC/static payload and retained manifests; preserve published payload identities |
| Development | `development/` | Separate, clearly labelled source-commit reference; publication still needs its own qualified payload and authorization |

These are relative route conventions, not live URLs. Confirm the actual repository/project base during artifact review, and derive internal reference/guide paths from the real DocC conversion. Do not assume the upstream's guide URL shape or copy its routing workaround without testing it. A correction to a frozen reference needs a reviewed successor; changing the current landing must not silently replace published versioned bytes.

## Public Swift-JSON reference and adaptation

Read-only inspection of public main at **`3f73fa98c7134957f64720a3fd421ef97a2c8068`** verified these source-level patterns:

- The [Native workflow](https://github.com/ThorFuchs/Swift-JSON/blob/3f73fa98c7134957f64720a3fd421ef97a2c8068/.github/workflows/native.yml) runs native/safety/docs/archive qualification, uploads the docs lane's generated Pages artifact and uses a separate protected deployment job with narrowly scoped Pages/OIDC permissions. Its automatic main trigger remains outside our explicitly initiated RC1 policy.
- [Documentation tooling](https://github.com/ThorFuchs/Swift-JSON/blob/3f73fa98c7134957f64720a3fd421ef97a2c8068/Documentation/DocumentationTooling.md) describes real symbol graphs, comment coverage, compiled examples, DocC diagnostics, manifests and direct-guide/sidebar acceptance.
- The [site builder](https://github.com/ThorFuchs/Swift-JSON/blob/3f73fa98c7134957f64720a3fd421ef97a2c8068/Scripts/build_documentation_site.py) separates checked-out source identity from latest stable metadata. Its references track main; frozen tagged documentation is linked separately. We add versioned Pages references under D15 rather than claiming the sibling already has them.
- The [metadata observer](https://github.com/ThorFuchs/Swift-JSON/blob/3f73fa98c7134957f64720a3fd421ef97a2c8068/Scripts/documentation_release.py) validates a retained GitHub release snapshot and advertises compiled DocC only when an actual uploaded asset exists. Its stable-only schema excludes prereleases.

[The retained public source snapshot](PublicationPolicy-2026-10-29/SWIFT_JSON_PUBLICATION_REFERENCE.json) records the observed commit, file blob identities/content hashes and reviewed text. This is source inspection, not a fresh browser/deployment or CI pass for either repository.

Our adapter has an independently versioned prerelease and one catalog. Use its own candidate/version input and exact source commit rather than the sibling's CLI version declaration, product inventory or dependency release number. Capture metadata from this adapter's actual published tag/release, with strict draft/prerelease and repository/asset identity checks. `0.1.0-rc.1` must remain a prerelease; an absence of any stable adapter release is a valid explicit state, not a reason to reuse an upstream version or stale label. An advertised download must actually exist.

Observe and retain release metadata during preparation/build, not through live API calls from a reader's browser. Configured invalid/stale identity must fail validation. A local offline preview may use explicit candidate/development identity without claiming a published release. Newly observed metadata becomes a hashed build input, and any resulting payload change needs a newly reviewed artifact identity.

For first publication, package and Pages operations may need separately scoped instructions: publish the approved package, observe its real release record, then review and explicitly authorize the resulting Pages payload. These remain D11's public-operation approvals, not permission to mutate a previously approved artifact. Preserve the already qualified native DocC archive when only landing metadata changes, and rerun affected site checks before deployment.

## Reviewed workflow requirements

| Stage | Required boundary |
|---|---|
| Native build/check | Approved Swift/SDK/DocC roles, fresh compiler symbol graphs, authored API comment coverage, compiled public examples, warnings-as-errors and exact source/lock receipts; active capacity/runtime guards |
| Static conversion/check | Actual base-path transform, landing/guide/reference routes, linked assets and navigator/search integrity, browser acceptance and payload/archive manifests |
| Artifact transfer | Package native archives without filename rewriting; verify downloaded artifacts and manifest hashes; retain failed receipts; Pages tar payload without symlinks/hard links |
| Deployment | Explicitly initiated after second approval; depends on the qualified artifact; no compilation; protected `github-pages` environment and reviewed source/ref restrictions; narrowly scoped Pages/OIDC write permissions |
| Postdeployment | Public source/version identity, route and asset checks, direct guide/sidebar/search/browser acceptance, actual URL/receipt and comparison with approved artifact hashes |

Pin every action to a reviewed full commit from its official repository and retain tag/commit provenance at implementation time. Reverify hosted runner/tool availability; old sibling pins and runner labels are not evidence of a new adapter workflow run. PR/untrusted checks receive read-only permissions and no deployment authority. Keep publishing credentials out of native/example checks.

These requirements follow [GitHub's custom Pages workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages), which describes the Pages artifact, linked build/deploy jobs, protected environment and deployment permissions. No new YAML is placed under active workflows until the concrete build/verification path is ready for review; existing disabled CI recipes remain unchanged.

## Decisions and open work

D15 confirms versioned release references, the current-release landing and separate development documentation. D12 keeps RC1 publication explicitly initiated. The destination, actual artifact/base-path correctness, concrete workflow resources and execution evidence still require review; no remote configuration changed.

Implement and qualify the native documentation/example and static-site lanes first. Then review the exact disabled/manual workflow and its resources, approve a concrete deployment only after candidate readiness, and retain the actual public verification. A file in this plan, a placeholder URL or a successful static source check is not deployed documentation.
