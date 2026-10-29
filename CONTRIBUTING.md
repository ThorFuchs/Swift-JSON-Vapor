# Contributing

Contributions should make the opt-in exact JSON, typed Codable or offline schema boundary more useful and easier to verify. RC1 is feature-frozen; defect fixes, documentation and qualification improvements are in scope. Read the [current decisions](Documentation/Release/RC1/DECISIONS.md) and [agent contract](AGENTS.md) before changing code or dependency/tool roles.

## Report a reproducible problem

Once this repository is public, use GitHub Issues for reproducible defects and ordinary non-security support. During local preparation, use the existing maintainer discussion. Include the source commit, exact package pins and lock hash, OS/architecture, selected compiler/package-manager/SDK roles, command and observed exit/result. State whether the problem affects exact JSON, a particular Codable model, schema admission/evaluation or Vapor transport.

Use a minimal generated fixture and expected behavior. Preserve decimal lexemes and Unicode scalar spellings when they are the problem; an editor's visual rendering is insufficient to identify a key. Describe what ran, what failed and what remains unexecuted. Never include credentials, customer request bodies or arbitrary private schema data. Sensitive vulnerabilities follow [SECURITY.md](SECURITY.md).

## Make a focused change

- Keep the root at two upstream packages and one shipping product. Preserve exact pins and macOS 27 unless the owner explicitly approves a rebaseline.
- Keep exact JSON separate from typed projection. Declare any numeric/key narrowing and Date/Data policy.
- Use public Swift-JSON/Vapor APIs and invocation-owned state. Do not suppress concurrency errors with unsafe Sendable assertions.
- Distinguish syntax, schema false, resource failure, cancellation and transport failure. Preserve failure atomicity and redacted host policy.
- Keep benchmark peers and fixtures in the separate Tools package. Preserve upstream licensing and attribution.
- Use meaningful Swift Testing regressions for behavior changes. Documentation-only edits need link/example/DocC checks appropriate to their scope, not invented native passes.

## Verify locally

The following checks do not resolve or compile the native graph:

```sh
python3 Scripts/check_bootstrap.py
python3 Scripts/check_public_docs.py
git diff --check
```

For native behavior, use the explicit approved profile and distinct Debug/Release lanes in [Getting started](Documentation/GettingStarted.md). The [demo guide](Examples/VaporServer/README.md) binds real TCP results to a discovered executable. The [public consumer](Examples/PublicConsumer/README.md) resolves its own lock outside the root. Run Linux on an actual native supported host; a synthetic profile test is not Linux execution.

Retain failed commands as well as successful ones. Respect the start reserve and active disk floor. Reclaim only identified repository-owned reproducible outputs after preserving receipts/hashes. A capacity or compiler blocker is not a test pass and does not justify unchanged repeats. Sanitizers, ordinary suites, diagnostics, consumer, HTTP and clean CI have distinct evidence.

For documentation, follow [Documentation tooling](Documentation/DocumentationTooling.md). Public examples require actual compile/run evidence, API comments require useful semantics, and a static link pass does not qualify DocC or a hosted site. Performance changes follow the separate [benchmark specification](Documentation/Performance/BENCHMARK_SPEC.md); no timing claim is required for an ordinary contribution.

## Prepare a review

Explain the observable problem and resulting behavior, the relevant public contract, commands/results and material limits. Keep the smallest useful reproducer, source/lock identities and any new exclusions. Use the [review template](.github/PULL_REQUEST_TEMPLATE.md). Review technical disagreements respectfully and keep reports focused on behavior and evidence.

Changes are reviewed locally during this bootstrap. Public issues/PRs, remote writes, CI dispatch and publication require the corresponding maintainer instruction. The [two-step release workflow](Documentation/Release/RC1/RELEASE_APPROVAL_WORKFLOW.md) governs candidate approval and public operations separately. No CLA or response-time commitment is asserted by this guide.
