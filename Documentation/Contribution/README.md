# Vapor contribution preparation — V04

Status: **PRIVATE PREPARATION / RC1 HOLD / NO PERFORMANCE CLAIM** (2026-11-25).
This is the working contribution plan, not an upstream endorsement, release
approval, platform expansion or permission to publish. Preserve RC1-D01–D16
and [the current 1.9.0 assessment](../Release/RC1/ASSESSMENT-2026-11-11.md).
EngineBench's STRICT_HOLD remains in force.

## Goal and scope

Offer Vapor users a small independently versioned, opt-in native Swift JSON
codec with exact values, finite library work limits, explicit typed conversion
and optional reusable offline schema validation. Demonstrate the actual
registered content pipeline; publish reproducible comparisons only after
independent correctness and measurement qualification. The default Vapor
codec, other media types, and the root two-package shipping graph are not
changed. This does not ask Vapor to replace Foundation or change its
NewCodable direction.

## V04.0 — immutable upstream and product baseline

Product base: `bb56fa8a8fddd0ad7bea8dd665f1145bc4c39c7b`.
Shipping root and genuine lock: Swift-JSON 1.9.0 at
`f2a0d12da7028edfbcb0cb307f19a921a3a12d03`, Vapor 5.0.0-beta.4 at
`88754c79b3bb298e2ff2765b092691aae8c757b1`. Swift 6.4, macOS 27;
native Linux x86_64 required for RC1. No new pins, locks or production APIs
in V04.0.

Read [Vapor #3598](https://github.com/vapor/vapor/issues/3598) and
[maintainer response](https://github.com/vapor/vapor/issues/3598#issuecomment-6123700368):
closed/not planned in October; maintainers intend NewCodable once landed,
and explicitly support custom content coders. The discussion raises
Codable overhead, memory and platform breadth (including Android).
Do not reopen as a demand for default replacement.

Compared immutable upstream source at the beta pin with
`170e682c79e88d4e8a2c8eaab2dbfb5b70968706` (observed main on
2026-11-25). Each pair of Git blob IDs was identical:

| Path | Both blob IDs |
| --- | --- |
| Sources/Vapor/Content/ContentCoders.swift | 144a0756ed987ebe89722455f2f46d8a2559de2b |
| Sources/Vapor/Content/ContentConfiguration.swift | bd01103bbe6a28fc86b6d031b2ff568aa2eaa0c7 |
| Sources/Vapor/Application.swift | fe80e2b1b408351bf4539d24c35e9ccf35665dcd |
| Sources/Vapor/Content/Content.swift | 1250385f76939c463bfaa2a68849db1cb959bfab |
| Benchmarks/VaporBenchmarks/Support.swift | 486a21fbf18b8663c0074ec4c2fbac1d746c3d22 |
| Benchmarks/VaporBenchmarks/ContentBenchmarks.swift | 8a6174a262ec326929ce824bbefbb345bed09be3 |

This is source identity evidence, not a successful build on main. Recheck
the actual upstream tip before proposing a patch. The beta remains the
release baseline. Qualify a moving-tip compatibility lane independently,
never resolve main as a scientific benchmark input.

### Actual changes in V04.0

`Tests/JSONVaporTests/ContributionContentTests.swift` uses ordinary
public JSONVapor imports and VaporTesting's public withApp helper. Two
test methods run the same five routes per configuration: GET single/100
items, POST small/single/100 items. Model shape follows upstream Item and
SmallPayload; POST bodies are built independently of either codec and the
complete response is checked against independently constructed models.
The oracle is a fresh Foundation decoder plus expected model equality;
this is a common typed-domain functional check, not an independent
exact-JSON oracle or a general Foundation replacement proof.

A test-only decorator checks that the requested encoder and decoder
actually execute (5 successful encode and 3 successful decode calls per
configuration). The JSON:API mapping is not replaced by the candidate.
No counting decorator, instrumentation or test client will enter a
timed codec benchmark. Existing exact/schema/cancellation tests remain
unchanged. Native compilation and both methods' execution: NOT_RUN.

## V04.1 — functional qualification and RC1

Use approved, ownership-enforced scratch storage and a correctness host
that is not reserved for EngineBench. No concurrent native builds or
measurements. Preserve existing release gates; no need to retest a known
capacity failure without remediation. Use exact current topic SHA and
actual genuine locks. Record tool roles, commands, exit codes, counts,
source/build/lock hashes and actual errors. Keep test logs and secrets
private; publish only reviewed minimal evidence.

Run targeted new test suite in Debug and Release, then full existing
shipping suites on the admitted native Mac and required native Linux
x86_64. Example command shape (not an executed receipt):
```sh
swift test --filter ContributionContentTests --scratch-path "$SCRATCH/debug" --force-resolved-versions
swift test -c release --filter ContributionContentTests --scratch-path "$SCRATCH/release" --force-resolved-versions
```
Use the existing Scripts/qualify.py and matching host profile for full
reproduction. Do not edit pins or disable sandboxing to make a gate pass.
Complete independent public consumer and demo live TCP witnesses on 1.9.0;
repeat exact, typed, error/redaction, userInfo, body limits, concurrent
request isolation and cancellation checks. ASan both platforms and
instrumented HTTP on at least one, TSan or the explicitly approved narrow
external compiler exception, clean hosted CI and documentation publication
remain separate required RC1 gates. Android/Linux ARM64 are not qualified;
do not claim parity with Vapor's full platform matrix.

## V04.2 — one independent laboratory

[Transfer inventory](BENCHMARK_TRANSFER.json) binds reusable historical
assets to exact Git blobs. Preserve Tools/Benchmarks and V0–V3 as historical
reproduction code; no new parallel scheduler, timer or evidence format.
Its genuine lock still pins Swift-JSON 1.7.0 and swift-yyjson 0.6.0.
Historical 13/15 eligible pairs belong to 1.5.1 and zero native timing
rows; do not transfer those status values to new versions. Do not manually
rewrite the old lock or republish raw fixtures.

EngineBench owns normative workload contracts, independent fixture/oracle
admission, timing, supervisor, failure records, measurement windows and
scientific eligibility. Review transfer with EngineBench #5/#24 after its
integration prerequisites. Reuse exact fixture identities (Twitter,
CITM, Canada), common DTOs, peer API constructors and mismatch diagnostics.
Reverify model coverage and all peer capabilities under current exact
pins (release 1.9.0 for the product-facing study; a separately declared
development SHA is a distinct cohort). C yyjson and swift-yyjson are
different contenders. Foundation is SDK-bound. Select simdjson and
NewCodable prototype revisions deliberately; unsupported rows stay
unsupported. Use no unreviewed private APIs.

Retain old contracts' out-of-interval consumption/teardown; do not
reinterpret them as EngineBench complete-operation results. Define
new versioned equivalent work and output classes. Two lanes:
common_interoperable and swift_json_exact; do not compare exact decimal
preservation with lossier numeric projection without labeling semantic
differences. Canada historical finite numericWorkUnits=8,000,000 is a
declared non-default policy, to be rechecked, never disable budgets.
Fixture rights/attribution review precedes redistribution.

| Layer | First contracts | Comparison boundary |
| --- | --- | --- |
| Raw | Fresh full parse/materialization; complete parse+traversal; prepared write | Same bytes, output class, semantic lane and declared lifetime |
| Typed | Small, synthetic 1024, local Twitter DTO; encode and decode separately | Same model, coverage/options, full observable output |
| Vapor | Component content coder and responder | Same route, config and body; no network |
| Service load | Later independent loopback HTTP protocol | Same offered load, requests, response/status, connection and client policy; not intrinsic engine parallelism |

Use an independent full-output oracle; a digest is a consumption witness,
not by itself evidence of semantic equivalence. Preserve every refusal and
do not rank incompatible/failed rows. No performance assertions from test
counts, old diagnostics or unsupported current runs.

## V04.3 — Vapor-native benchmark compatibility

Vapor's [native suite](https://github.com/vapor/vapor/tree/170e682c79e88d4e8a2c8eaab2dbfb5b70968706/Benchmarks)
is a useful additional, upstream-reproducible measurement interface, not
the scientific authority of EngineBench. Its Support.swift currently uses
a fixed ContentConfiguration.default() both for the benchmark Request
constructor and default Application. A/B comparisons must inject the same
selected ContentConfiguration into *both* construction paths (and the
network server when applicable). A test-only witness must demonstrate
which coder ran; remove it from measured paths. Preserve existing
Foundation benchmark names and behavior. Prepare any change on a local
review branch/fork only after the contribution scope is reviewed.

First mirror upstream content.JSONEncoder-single-item,
content.JSONDecoder-single-item, content.decode-JSON-body-small,
content.decode-JSON-body and content.decode-JSON-array-of-100. Add
explicitly named typed echo/encode and e2e variants only with equivalent
complete body/status checks. Use a common prebuilt fixture independent of
peer serialization, same model, per-call allocation/lifetime, configuration
and measurement scope. No special schema validation on only one peer.
Complete output oracle outside timed region if using Vapor's existing
boundary; do not mix it with EngineBench's different timed consumption.

Use distinct builds/modes for instructions, malloc count, CPU and wall
time following upstream methodology; never compare instrumented and
uninstrumented values. Network metrics include client cost unless separately
instrumented. Peak RSS, logical retention, allocation count, CPU, wall
latency and request throughput remain distinct metrics. No p99 without
adequate independent observations. No measurement until lab admission and
explicit authorization. Do not inherit upstream sandbox-disabling examples
as a blanket build policy.

## V04.4 — NewCodable and platform research (separate from RC1)

The current shipping adapter creates an exact tree then invokes native
Codable, and writes via the reverse path. Swift-JSON has composed byte
coding APIs with an intersected cumulative budget. Evaluate these in a
separate contract/design experiment: budget intersection is not equivalent
to current stage-specific budgets, and changing default behavior needs
adversarial tests, review and requalification. Profile actual parser,
conversion, writer and adapter overhead before optimizing.

Track the [prototype discussion](https://forums.swift.org/t/new-codable-prototype-available-for-feedback/85186)
and [Foundation encoding](https://github.com/swiftlang/swift-foundation/issues/1833) /
[decoding](https://github.com/swiftlang/swift-foundation/issues/1834).
Probe exact public compiler/API availability and retain compiler/branch
identity. Separate legacy Codable, CommonCodable and JSON-specific
protocols; do not claim apples-to-apples when model contracts differ.
No NewCodable shipping dependency or API change in RC1. Independently
investigate Android portability and its dependency/platform support
before proposing a default framework integration.

## V04.5 — contribution and publication gates

1. Private review: stable source-bound adapter, verified exact graph,
   complete RC1 decision record, reproducible examples, platform and
   safety limitations; review source/history, local paths, credentials,
   dataset rights and private historical artifacts before any public
   repository operation.
2. Performance: separate EngineBench acceptance, exact pinned reproducible
   evidence; include all relevant failed/unsupported cases. Aim at
   competitive speed/memory, not a preordained result. Agree equivalence
   margin/statistical methodology before comparison.
3. Draft maintainer outreach after reviewing findings. Ask which benchmark
   or integration change would be welcome; do not ask to replace
   Foundation by default. A private example/PR can be reviewed without
   implying official endorsement.
4. Separate explicit approval for candidate readiness and named public
   operations, then postpublication verification as specified by RC1.
   No external comment, tag, CI enablement or visibility change now.

### Draft outreach (not sent; update with actual evidence before use)

Hi Vapor maintainers — thanks for clarifying the custom-coder path and
NewCodable direction in #3598. We have been developing Swift-JSON, a native
Swift JSON library with exact decimal/scalar-key semantics and finite
resource policies, and an opt-in Vapor 5 content coder using the public
ContentConfiguration API. We are preparing compatibility and independent
correctness/performance evidence, including equivalent typed-model work
and the existing Vapor benchmark fixtures. We are not proposing to change
Vapor's default JSON implementation. Would a small reproducible integration
example or a focused configurable content-benchmark contribution be useful?
We would be happy to share the actual supported-platform matrix and results
once verified, and to follow your preferred contribution scope.

## Current decision

V04.0 source inspection and test preparation only. V04.1 native checks,
V04.2 migration implementation, V04.3 benchmark patch/measurements, V04.4
research and V04.5 public operations remain open. Neither Swift-JSON nor
Vapor upstream nor EngineBench has been modified by this branch.
