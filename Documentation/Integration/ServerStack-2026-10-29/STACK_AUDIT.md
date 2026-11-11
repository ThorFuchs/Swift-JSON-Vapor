# Swift on Server stack integration audit

29 October 2026 · Local review · No baseline migration or release approval

**The ownership model fits; the complete four-repository stack is not yet qualified.** JSONVapor and LiquidVapor can occupy distinct Vapor services, but a shared application must resolve one real dependency graph and qualify their composition. Content adds inconsistent fixed dependency selections and unfinished rich exposure/host services. The real full resolve succeeds while selecting the older JSON revision, so independent baseline verification is essential. Compatible declarations, individual test suites and a successful Liquid probe do not establish an integrated production runtime.

This audit preserves shipping source, manifests, locks, platforms and all sibling working trees. It uses committed snapshots and records active work separately. Findings are bounded to these identities; sibling work may advance afterward.

| Repository / component | Frozen identity | Selected inputs / scope |
|---|---|---|
| Swift-JSON-Vapor | `5f1c2d65a2b0ade42d2983c2a98ebb3a5dfb17d3` | Swift-JSON 1.7.0 at `8557bade…`; Vapor beta.4 at `88754c79…`; macOS 27; scoped Mac qualification, CONDITIONAL |
| Swift-Liquid-Vapor | `d64691cc8625c0599cc614ab849894815ca85782` | Liquid 1.3.1 at `fb81cf4f…`; same Vapor commit; macOS 26.2 declaration, minimum-OS runtime unqualified |
| Swift-Liquid primary checkout | `4890596053f0489d0f3715e42636c5b7614efd85` | Dependency-free core; this checkout is not the rich candidate or the adapter's selected revision |
| Swift-Liquid rich candidate | `902ecadadf9bca20adc5b496ddec47f058e016a3` | Isolated exact-registry/system-environment successor; independent sibling probe reports 22/22; broader final qualification was running when inspected; not selected by either adapter |
| Swift-Content-Collections | `aefd2f945d72c88e1449b3c3bfd8ed613d4511f6` | Direct Swift-JSON `1a0306d0…`, NIO 2.104.0, NIO SSL `15e0b9e4…`, Crypto 5.0.1; bounded descriptor/request prerequisites; complete exposure and rich host remain open |

[Inventory](INVENTORY.json) records full commit/tree/manifest/lock identities and dirty state. Content's branch advanced from the initially observed `2148217` during review; the audit froze the later committed `aefd2f9` before creating resolution inputs. Planning files present outside that commit were not promoted to qualified source. A final read-only observation found Content at `4df69ee2a7f5f9cf92d12dff1fde4c83a2d0a0f7`; its root manifest and lock hashes were unchanged. That later source is not substituted for the frozen audit or granted new acceptance. The three linked chats were read for coordination context; no outbound messages, sibling edits, repins or remote writes were made.

## Intended composition and ownership

```mermaid
flowchart TD
    Host[Application host: authorization, lifecycle, error and output policy]
    Vapor[Vapor 5: transport, body admission and services]
    JV[JSONVapor: exact JSON HTTP and optional typed Content]
    LV[LiquidVapor: ViewRenderer and ordinary model admission]
    Bridge[Separate ContentCollectionsLiquid adapter — pending]
    CC[Content Collections: storage, compilation, generations and exposure]
    J[Swift-JSON: exact values, numbers and schema]
    L[Swift-Liquid: template language and evaluation]
    Host --> Vapor
    Vapor --> JV
    Vapor --> LV
    Host --> CC
    JV --> J
    CC --> J
    LV --> L
    Host --> Bridge
    Bridge --> CC
    Bridge --> L
```

These are ownership/composition edges, not a proposal to add every arrow as a root SwiftPM dependency. Content's root excludes Liquid and Vapor. Its separate adapter may import Core/JSON/Liquid, with no Storage/Compiler/Vapor dependency. Liquid stays dependency-free. JSONVapor stays a one-product, two-upstream-package adapter. The application owns composition; none of the libraries becomes the orchestration framework for its siblings.

Vapor beta.4's public `Application.ServiceConfiguration` accepts `contentConfiguration` and `viewRenderer` together at initialization. JSONVapor configures only `application/json`; LiquidVapor produces `View`/HTML. They need no competing default JSON encoder or second template engine. This is source/API evidence; joint runtime acceptance is separate.

## Findings

### S01 — One application graph is a release prerequisite

The two adapters' existing locks share 30 identities at the same selected revisions. Vapor's version-vs-revision declaration differs, despite the shared commit. The real two-adapter consumer resolved successfully with 32 pins; every checkout and frozen input matched. Seven transitive revisions changed from the JSONVapor reference graph; none was accepted as native-qualified by this audit. A combined consumer's genuine lock is its own artifact, not a concatenation or byte-for-byte copy of either package lock. New transitive choices require review and requalification.

Content and JSONVapor require different immutable Swift-JSON revisions: `1a0306d076a08c8c43281f91412a11cd744ff3f6` versus released 1.7.0 at `8557badef562cf2f059e964c113d4a7f60ecbe6c`. One SwiftPM package identity cannot provide both selections in one process. Content also pins NIO SSL `15e0b9e495786807272dd4891fa4bac76aa43034`; both adapter locks selected `322f3c2a4a21df31c84ca416bf65ee5e9059e440`. The actual 33-pin full-stack resolve selected Content's JSON revision and NIO SSL revision with exit zero. Its managed checkouts are clean, but the JSON selection does not match JSONVapor's approved 1.7.0 baseline; this is a failed baseline check, not a failed resolver. Do not infer compatibility from the successful exit or silently accept the selected older dependency. The swift-collections lock difference (1.7.3 versus 1.6.0) is transitive drift to review, not by itself proof of incompatibility. NIO 2.104.0 and Crypto 5.0.1 currently match.

The [resolver results](RESOLUTION.md) retain both genuine locks, exact commands and the failed identity checks. The successful full resolve proves why a post-resolution assertion of the approved immutable revisions must be mandatory. No shipping pin was changed, no dependency override or mirror was installed, and no failed resolve is called a real lock.

**Next owner gate:** deliberately select one common dependency baseline and constraint form. Content's Swift-JSON review should consider the already released 1.7.0, while preserving its existing source-bound qualification until API/report/persistent/consumer checks pass. Do not make an incidental upgrade to repair composition.

### S02 — Rich Liquid APIs exist in a candidate, not in the pinned Vapor integration

LiquidVapor's two shipping methods invoke the legacy `[String: LiquidTemplate]` path; root lookup also uses Swift String dictionary equality. The core candidate adds an actual exact registry and a parsed rich `render(_:environment:registry:)` route. Its profile-aware registry and terminal system errors are a substantive prerequisite, but they are not wired into the shipping renderer. Root and nested partial lookup must migrate together; exact JSON keys do not fix canonical template aliases. Do not use template-name equality as authorization.

The sibling's retained 22-case probe covers reproduced indexing, integer arithmetic, `compact`, `sum`, partial/loop controls and child-decoration retention. Earlier failures at `137d48c` are not current defects at `902ecad`; the withdrawn `uniq` concern is not a finding. The audit retains those distinctions. The probe was observed and hashed, not independently rerun here, and does not replace the owner's full candidate qualification or a Vapor HTTP consumer.

**Next owner gate:** accept a fixed qualified Liquid candidate, then explicitly approve the additive LiquidVapor exact/rich surface and pin migration already proposed by that owner. Preserve ordinary APIs and source compatibility. Do not transport rich values through generic Encodable or downgrade to ordinary objects.

### S03 — Content has prerequisites, not an accepted exposure-to-render pipeline

`ContentCollectionsLiquid` still has an intentional compile guard and a separate scaffold manifest selecting Liquid `80fc06cf…`, which differs from both LiquidVapor's pin and the rich candidate. Its guard text describes the selected source's missing contract; it must not be removed merely because another checkout contains new declarations.

Content now has bounded resident descriptor and exposure-request prerequisites. Those do not mint a semantic generation, verified read/pin/continuation, prepared exposure, qualified representation or publication map. The current request contract explicitly says `acceptedExposureIssued: false`. Public Liquid construction and opaque identity bytes likewise do not attest Content provenance. No fixture or host wrapper can manufacture acceptance to make a demonstration green.

**Next owner gate:** actual owning Content gateways, then the separate public adapter, then a real accepted-exposure consumer. The Content review also retains open declared-type vocabulary and S13 none/empty encoding decisions; do not infer descriptor facts from a JSON value kind. Preserve none versus admitted-empty descriptor state, per-field omission status, exact owners and retained regions.

### S04 — The JSONTransform gate needs a fresh capability review

The selected Content JSON revision lacks the JSONTransform product. Released 1.7.0 does contain it, with public compile/scoped execution/report APIs. Therefore “Swift-JSON has no transform product” is no longer a correct ecosystem-wide statement. At 1.7.0 the inspected public carrier is `JSONTransformOutput.value`; the public program surface inspected here has no persistent program codec or public source ordinal/token membership channel. Content T15 requires those capabilities as well as evaluation. Product presence alone cannot close T15, complete canonical plan encoding, seals or atlas qualification. The local Swift-JSON main checkout is also not release authority.

**Next owner gate:** a symbol-by-symbol S04 requirement/capability crosswalk on the chosen released revision, with public consumers and precise remaining upstream requests. No replacement evaluator or internal package-only API calls.

### S05 — Exact JSON and Liquid numeric projection have different domains

JSONVapor's direct path preserves exact JSON decimals and scalar-distinct keys. Its typed Codable route deliberately follows the requested Swift model. Liquid's Int/Double value domain is narrower. Content already specifies the right explicit boundary: `exact-native-v1` uses public bounded Int conversion then exact binary64; `0.1` must reject there. `0.5` and a 64-bit-Int `9007199254740993` are admitted exactly. Uniform `decimal-text-v1` changes every number to normalized text; `finite-rounded-v1` is opt-in with reportable fidelity changes. Neither is an automatic fallback after resource/cancellation failure.

No `[String: Any]`, Foundation JSON roundtrip, generic Codable detour or `LiquidValue(json:)` substitutes for direct case projection. Ordered exact entries preserve canonical-equivalent data keys. Conversion exactness also does not certify all later Liquid arithmetic/filter behavior.

**Next acceptance:** one source-bound cross-layer vector set for large integers, 0.1/0.5, huge exponents, negative zero semantics, duplicate/escaped/scalar-distinct keys, missing/null and all explicit projection policies. No data-layer algorithm is reimplemented in an adapter.

### S06 — The host must own one concrete error and lifetime policy

Both adapters propagate errors and use separate finite stage limits. Content has its own ancestor ledger, escrow and retained leases. Those do not automatically become one end-to-end CPU/RSS/time budget. A composed host must admit concurrency, retain actual owners through asynchronous use, settle real public reports and conservatively account unreported work. No host counter may certify unobserved internal work.

The existing examples have different scoped failure policies. JSONVapor's real HTTP/1.1 cancellation witness is empty 500 plus connection close; Liquid's policy example has typed/synthetic 503 cases. Neither establishes how a shared host handles an actual disconnect. Choose and test the complete middleware order and every log sink; map only typed admitted categories, never arbitrary error descriptions to client errors. A response boundary alone does not redact an earlier logger.

Rich output needs reviewed source and actual HTML placement, complete policy/source/output/qualifier identity, exact-once emission and trust stripping on explicit value/custom-filter boundaries. Fixed Content render time must be supplied; ordinary Liquid's wall-clock default remains valid outside that profile. Prepared resource URLs additionally require access-partition authorization, admitted bytes/media, generation retention for future requests and actual publication retirement behavior. A digest URL or a short request pin is insufficient.

**Next acceptance:** the shared buffered host, real generation ownership, failure-injected render/delivery cleanup, mixed JSON/HTML concurrency, redaction and subsequent healthy recovery. No generic “Content host” stub qualifies it.

### S07 — Support is the intersection of executed tuples

The full current stack has a macOS 27 floor because JSON and Content require it. Liquid's lower core platforms and LiquidVapor's 26.2 declaration do not lower that intersection, and no manifest is widened or raised by this audit. Required native Linux x86_64, safety and clean CI remain separate open gates; ARM64 Linux is deferred for JSONVapor. ASan results in LiquidVapor do not qualify JSONVapor or Content. Existing TSan blockers need their actual scoped policy; no cross-repository waiver is implied.

## Proposed integration sequence

The [machine-readable acceptance plan](STACK_ACCEPTANCE.json) is a proposal and test matrix, not adopted pin or execution evidence:

1. Reconcile one immutable graph; review the precise direct constraints and genuine composite lock before building.
2. Qualify one small ordinary Vapor host using JSONVapor and the selected LiquidVapor in the same app. Keep exact JSON, typed JSON and ordinary HTML routes distinct.
3. Finish and accept the exact/rich Liquid candidate, then migrate the separate Vapor adapter at an explicitly selected revision.
4. Complete actual Content exposure/adapter ownership and S04 requirements independently; do not block unrelated work or bypass their guards.
5. Qualify the real Content → projection → rich Liquid → buffered Vapor response/resource path, with complete host policy and generation/lifetime evidence.
6. Run the required platform/safety/clean-consumer lanes on the final combined graph. Retain each repository's independent release lifecycle and approvals.

**Disposition:** architectural alignment is promising; current pinned full-stack integration is HOLD. Individual repositories retain their existing scoped statuses. No shipping source/lock/pin/toolchain/deployment was changed and no runtime composition pass is asserted by this audit.
