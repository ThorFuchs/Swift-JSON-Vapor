# Server stack integration

The [29 October cross-repository audit](ServerStack-2026-10-29/STACK_AUDIT.md) compares Swift-JSON-Vapor, Swift-Liquid-Vapor, Swift-Liquid and Swift-Content-Collections at recorded immutable revisions. It includes a real dependency-resolution attempt, exact manifest/lock identities, sibling candidate distinctions and a proposed acceptance plan.

The application owns composition: transport/HTTP policy in Vapor, exact JSON/schema in Swift-JSON, JSON HTTP adaptation in JSONVapor, template semantics in dependency-free Liquid, view adaptation in LiquidVapor and accepted content/exposure authority in Content Collections. The separate ContentCollectionsLiquid integration remains a distinct package and ownership gate.

Full-stack acceptance is a separate composition track. It does not silently add Content features or extra shipping dependencies to JSONVapor RC1, promote a sibling candidate or waive any repository's release gates. Preserve individual release/version lifecycles while agreeing a compatible application dependency baseline and real public consumers. Source/API review and isolated library results do not substitute for that combined graph and host qualification.

Run `Scripts/audit_server_stack.py --help` for the read-only commit/lock inventory. Its output explicitly does not grant resolver, native or runtime qualification. Use fresh output paths and retain current dirty-state observations separately from committed source snapshots.

The [30 October resumed candidate checks](StackBaseline-2026-10-30/Resume/EXECUTED.json) supersede the earlier capacity refusal: 14 portable Debug tests and eight public-consumer assertions passed; all 75 negative probes and the positive rebuild passed. This is isolated candidate evidence, not a full-stack qualification. The [indexed receipts](StackBaseline-2026-10-30/Resume/INDEX.json) retain the separate runs and graph identities.

The [30 October combined candidate](StackComposite-2026-10-30/README.md) resolved the intended JSON/Vapor commits and built the three public products together in Debug. It also records the exact swift-collections and NIO SSL selections and their remaining qualification gates.

The [shared Vapor host witnesses](StackHost-2026-10-30/README.md) exercised mixed exact JSON and rendered HTML, typed JSON and scoped TLS on macOS ARM64 in separate Debug and Release builds. Content was imported but was not exercised as a data source.

The [combined-graph Content Core cases](StackCore-2026-10-30/README.md) passed 14 XCTest cases in each of Debug and Release with swift-collections 1.6.0; their scope remains limited to the portable Core suite.
