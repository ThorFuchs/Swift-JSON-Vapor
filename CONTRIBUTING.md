# Contributing

Thanks for considering improvements to native Swift JSON integration for Vapor.

**Before a PR:** explain the specific public use case, failure mode and source/API pins; add a fixture and expected behavior; state whether it applies to exact raw JSON, typed Codable, schemas or Vapor HTTP. Tests should use Swift Testing, include Debug/Release and account for strict Swift 6 concurrency. For performance claims, follow `Documentation/Performance/BENCHMARK_SPEC.md`, include raw receipts and cite any semantic exclusions. Do not embed private real-world payloads or commit benchmark fixture copies before reviewing redistribution rights.

We intentionally avoid changes to Vapor's default content pipeline, public API mirroring of unreleased NewCodable and lower Apple deployment promises without proof. The discussion/reference [Vapor issue #3598](https://github.com/vapor/vapor/issues/3598) is background context, not an endorsement by Vapor maintainers.

Changes must be reviewed locally by the maintainer; initial agents may not open public PRs or push branches.
