# Community strategy and upstream collaboration

We want useful, independently reviewable contributions to Vapor 5, not a demand that Vapor replace its native JSON stack. Public interest was demonstrated in [Vapor issue #3598](https://github.com/vapor/vapor/issues/3598); maintainers described experimental NewCodable as their likely future path and confirmed pluggable user coders. This is **not** an endorsement of Swift-JSON or this package.

**Proposed three-stage contribution path:**

1. Deliver a clean, demonstrably working Vapor 5 opt-in exact JSON codec and schema-validation example, with no runtime YYJSON dependency. Publish compatible, portable Linux evidence and a careful limitations table.
2. Publish *independent* benchmarks with pinned upstream fixture hashes, exact target models, distinct lanes and raw receipts. Include NewCodable when it can be reproduced on a pinned supported SDK; never borrow past results as new measurements.
3. After credible evidence, discuss one small possible upstream documentation or compatibility improvement with Vapor maintainers (e.g. an exact JSON addon example). Ask for needs; do not submit a large automatic framework replacement PR.

Be respectful of existing YYJSON and NewCodable work. Pure native Swift is an architecture and safety property, not in itself proof of higher throughput, fewer allocations or broader portability. Swift-JSON's mathematical exactness, schema admission and deterministic behavior are the most concrete differentiators.

## Broader adjacent strategy

A future portable Content Collections engine, tentatively `Swift-JSON-Collections`, should remain an independent package depending only on Swift-JSON. Fluent can be an optional collection data source; Swift-Liquid can consume a deliberately defined presentation projection; Vapor becomes a host integration. Do not put ORM, site-generator or search-index implementations in this repository merely because they are valuable later.
