# Executed composition resolution

**Resolver success and baseline acceptance are distinct.** All commands used the approved release Swift 6.4 PM, Xcode 27.2 Swift 6.4.2 compiler/SDK and Xcode manifest/plugin libraries. They ran serially against frozen committed source/test snapshots, with a 4 GB start reserve, 2 GB active floor and a 300-second resolve deadline. Verification commands used smaller explicit guards. No shipping lock, mirror, dependency constraint or sibling source was edited. The three-root consumer selects ContentCollectionsCore; resolution loads Content root constraints, but no Content target was compiled. The separately guarded ContentCollectionsLiquid scaffold is not part of this resolver input and remains an additional migration gate.

| Attempt | Actual result | Evidence |
|---|---|---|
| Cold JSONVapor + LiquidVapor resolve | Timed out, exit 124, during managed checkout creation; no completed lock | [Command](Evidence/adapters-resolve.json), [log](Evidence/adapters-resolve.log) |
| One justified warm completion | Exit 0; genuine 32-pin lock | [Command](Evidence/adapters-resolve-warm.json), [lock](Evidence/Adapters/Package.resolved), [retry reason](Evidence/RETRY_REASON.json) |
| Composite adapter identity/checkout verification | All 32 managed checkouts clean and lock-matched; selected direct commits match; frozen inputs unchanged | [Command](Evidence/adapters-verify.json), [result](Evidence/ADAPTER_GRAPH_VERIFIED.json) |
| Content + both adapters resolve | Exit 0; genuine 33-pin lock | [Command](Evidence/fullstack-resolve.json), [lock](Evidence/FullStack/Package.resolved), [source-cache disclosure](Evidence/FULLSTACK_SOURCE_SEED.json) |
| Full-stack approved-identity verification | Exit 1, baseline failed; all 33 managed checkouts clean/lock-matched and frozen inputs unchanged | [Command](Evidence/fullstack-verify.json), [result](Evidence/FULLSTACK_BASELINE_VERIFIED.json) |
| Combined build / native runtime / HTTP / sanitizer | Not-run; no such pass inferred | [Executed matrix](EXECUTED_MATRIX.json) |

## The reproducible mismatch

The unchanged frozen JSONVapor manifest selects exact Swift-JSON 1.7.0 (`8557badef562cf2f059e964c113d4a7f60ecbe6c`). The unchanged frozen Content manifest requires revision `1a0306d076a08c8c43281f91412a11cd744ff3f6`. This real SwiftPM run resolved the composition to the latter revision with **exit 0**. The lock has no Swift-JSON version label, and its actual clean checkout is the older revision. That is not the adapter's qualified baseline. It cannot be accepted by observing a successful resolver, finding an import named JSON or copying a reference lock.

NIO SSL likewise selected Content's `15e0b9e495786807272dd4891fa4bac76aa43034` rather than the adapters' reference `322f3c2a4a21df31c84ca416bf65ee5e9059e440`. These are dependency selections in a separate audit consumer, not changed shipping pins. No build was started to turn the inconsistent baseline into native acceptance.

The adapter-only graph kept Swift-JSON 1.7.0 and the shared Vapor commit. SwiftPM represented Vapor using its revision form, which is why the unchanged root-specific `Scripts/verify_graph.py` rejected its full state shape after checkout comparison. [The original refusal](Evidence/adapters-reference-verifier.json) and stderr are retained. A separate read-only composite verifier checked actual revisions and all managed source against the genuine lock; the root release check was not weakened or relabelled. The [verification helper](Evidence/Helpers/verify_composite_graph.py) is retained with its own hash in the results.

## Transitive changes also need qualification

The adapter-only resolve selected seven newer transitive revisions than JSONVapor's reference graph: console-kit beta.3, swift-certificates 1.21.1, swift-configuration 1.4.0, swift-crypto 5.0.3, swift-log 1.16.2, swift-metrics 2.13.0 and swift-nio-extras 1.35.2. [The exact diff](Evidence/ADAPTER_GRAPH_DIFF.json) retains complete revisions. Liquid is the one new identity; Vapor's state metadata changed form without changing its commit. None of these fresh transitive selections inherits previous runtime qualification.

The full graph instead selected Crypto 5.0.1 under Content's direct constraint and swift-collections 1.6.0 rather than Content's reference lock's 1.7.3. Both actual locks are preserved. A library's own lock does not force the application to use that entire qualified graph. Review the complete application's selected closure and bind its actual runtime evidence.

## Reproduction boundary

[Inventory](INVENTORY.json) identifies exact original repository/commit/tree and manifest/lock hashes. [Snapshot identities](Evidence/SNAPSHOTS.json) bind every frozen source/test file. [The source transport](Evidence/source-snapshots.tar.gz) contains those partial package snapshots, including complete Sources/Tests and original Package.swift; it is not a full repository/archive qualification. Consumer inputs are retained under [Adapters](Evidence/Adapters/Package.swift) and [FullStack](Evidence/FullStack/Package.swift). They were resolution-only inputs; their import-only entry points are not runtime test drivers.

For another checkout, extract the source transport and replace only the top-level consumer's two/three local snapshot locators with the extracted paths. Do not change any snapshot's upstream URL constraints or seed a consumer lock. Use `Scripts/qualify.py --package <consumer> --wave <fresh-wave> --profile <actual-host-profile> --label <fresh-label> --lane <separate-lane> --timeout 300 --min-free-bytes 4000000000 --disk-floor-bytes 2000000000 -- swift package resolve`. Keep the newly generated lock and verify its actual checkout identities. Original raw receipts contain the full original absolute commands, environment, source maps, capacity samples and exit statuses.

The initial snapshot-preparation Python-version error, cold timeout and root-checker refusal are retained separately. No failure is erased by the later successful resolves. Source-only caching is disclosed; no compiled product or reference lock was seeded. Release, platform, safety and real integrated host checks remain open.
