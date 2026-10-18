# Architecture — JSONVapor v0.1

## Charter

Provide Vapor users an **opt-in** native-Swift exact JSON path and reusable offline JSON Schema validator without changing Vapor 5 or Swift-JSON itself. Shipping package has one product `JSONVapor`, Swift 6 language mode, only two direct upstream packages (`Swift-JSON` and `vapor`), and no raw C/C++/yyjson code. No routine imports of nonpublic SPI.

## Three distinct work boundaries

1. **Exact JSON:** `Data` → `JSONParser` → `JSON` → `JSONWriter` → `Data` → `JSONVaporResponse`. Preserves mathematical decimal equality, decoded-scalar key identity and strict grammar. Original whitespace and numeric lexeme spelling are not guaranteed with default normalized output; choose writing policy deliberately.
2. **Typed content:** Vapor `ContentEncoder`/`ContentDecoder` → Swift-JSON's **native** `JSONValueEncoder`/`JSONValueDecoder`. Values such as arbitrary decimals, duplicate decoded keys and canonically distinct JSON keys may not fit a requested Swift model. Typed `Float/Double` conversions follow native Codable's documented finite rounding. `Date`/`Data` strategies are explicit and should not imply exact Foundation byte output.
3. **Schema admission:** JSON source → `JSONSchemaDocument` → `JSONSchemaCompiler` immutable plan at startup → `JSONSchemaValidator` per request → semantic verdict. False is ordinary invalidity; compilation, missing resources, timeout/quota and cancellation throw. No implicit network lookup of `$ref`. The bootstrap accepts a root document with built-in references; explicit external registries are a later scoped API.

## Resource ownership and concurrency

All public adapters are immutable structs retaining existing Sendable facades. Each JSONParser/Writer/ValueEncoder/ValueDecoder call and each schema evaluation creates its own mutable native state. No unsafe global switches, singleton mutable parsers or shared request state. JSONVaporResponse owns a JSON value and encoder configuration; nothing request-specific is cached globally. `Task.checkCancellation()` fences appear before/after selected boundaries; the underlying Swift-JSON API is responsible for its internal checked progress.

**Current gap**: parse, model conversion, serialization and schema evaluation each have separate finite meters. There is no single multi-stage global work/RSS/wall-clock budget in JSONVapor v0.1. Don't add stage counters or report a combined quota merely by summing incomparable metrics. A future composite policy must handle copying/intermediate values and successful output under one explicit end-to-end contract.

## Vapor 5 integration

Vapor 5.0.0-beta.4 supplies `ContentConfiguration.use(encoder:for:)`, `.use(decoder:for:)`, `Application.ServiceConfiguration(contentConfiguration:)`, `ContentEncoder` and `ContentDecoder` with forwarded Sendable `userInfo`. Use those directly. `ContentConfiguration.useJSONVapor` updates only the `application/json` mapping; `application/vnd.api+json` and any custom media-type remains untouched. Call this **before creating Application**; unlike Vapor 4, Vapor 5's services are configured during construction.

`Request.parseExactJSON()` delegates collection to Vapor's body abstraction, which controls buffering and route admission. Host applications should set their transport size/rate policy before accepting untrusted bodies. JSONWriter returns a complete buffer; `JSONVaporResponse` constructs a standard JSON Content-Type response without mixed-order partial writes.

## Boundary diagram

```text
                  User Request
                       |
        Vapor 5 HTTP / body admission
                       |
                 JSONVaporCodec
                 /          \
              exact         Codable
               |               |
             JSONParser    JSONValueDecoder
               |               |
          exact JSON       Swift model
               |
       JSONVaporSchema (optional)
               |
    JSONWriter -> JSONVaporResponse
               |
             HTTP
```

The native Swift-JSON API and its published schema product remain independent of Vapor. The separate benchmarks add YYJSON only in `Tools/Benchmarks`, and example programs are separate consumers.

## Non-goals in initial release

Not a default framework-wide replacement; no HTTP streaming encoder/decoder; no database/Fluent plugin; no LiveView; no ORM; no Content Collections package; no network schema resolution; no speculative backend SIMD or GPU code; no claim of verified NewCodable interoperability; no iOS runtime nor WASI Vapor qualification; no automatic error-body display of diagnostic paths; no analytics/monitoring backend.
