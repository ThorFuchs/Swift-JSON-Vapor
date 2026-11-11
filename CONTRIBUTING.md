# Contributing

Contributions should make the opt-in exact JSON, typed Codable or offline schema boundary more useful and easier to verify. RC1 is feature-frozen; defect fixes, documentation and qualification improvements are in scope. Follow the [lean process](Docs/ADR/0001-lean-process.md), the [current assessment](Documentation/Release/RC1/ASSESSMENT-2026-11-11.md) and the [agent contract](AGENTS.md) before changing code or dependency/tool roles.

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

Run `Scripts/test.sh` with Swift 6.4 and include the command and outcome in your change review. Run `python3 Scripts/check_public_docs.py` for documentation changes. For platform, HTTP or public API changes, also run the relevant native consumer, demo and platform checks described in the [current RC1 assessment](Documentation/Release/RC1/ASSESSMENT-2026-11-11.md). Distinguish failures, unavailable checks and historical results from passing tests.

Sanitizers and native Linux require their own runs; a macOS test or an unexecuted CI plan does not establish them. Benchmark claims need separate correctness and measurement evidence.

## Prepare a review

Explain the observable problem and resulting behavior, the relevant public contract, commands/results and material limits. Keep the smallest useful reproducer, source/lock identities and any new exclusions. Use the [review template](.github/PULL_REQUEST_TEMPLATE.md). Review technical disagreements respectfully and keep reports focused on behavior and evidence.

Changes are reviewed locally during this bootstrap. Public issues/PRs, remote writes, CI dispatch and publication require the corresponding maintainer instruction. The [two-step release workflow](Documentation/Release/RC1/RELEASE_APPROVAL_WORKFLOW.md) governs candidate approval and public operations separately. No CLA or response-time commitment is asserted by this guide.
