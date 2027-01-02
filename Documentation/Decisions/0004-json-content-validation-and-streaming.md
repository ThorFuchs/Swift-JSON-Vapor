# ADR 0004: `JSON` as content, schema middleware and streamed records

- Status: proposed on 2026-12-29
- Issue: [#12](https://github.com/ThorFuchs/Swift-JSON-Vapor/issues/12)

## Context

Exact values needed `parseExactJSON` and `JSONVaporResponse`, every route repeated its schema check, and bodies with many records had to be collected first.

## Decision

1. **`JSON` conforms to Vapor's `Content`.** For `application/json` it always uses Swift-JSON, with the codec registered by `useJSONVapor(_:)` or the default one. Otherwise `JSON` would lose digits in Foundation's coders whenever an application did not opt in. Vapor picks the coder inside generic code, so `JSON` needs its own `decode` and `encode` overloads; `[JSON]` and models with a `JSON` property still follow the registered coder.
2. **`JSONVaporSchemaMiddleware` lets no body through unchecked.** A body with another or no content type answers `415`. Only an empty body passes, and not for `POST`, `PUT` or `PATCH`.
3. **`Request.jsonRecords` and `JSONVaporStreamResponse` stream NDJSON and RFC 7464 text sequences.** Reading pulls from the connection on demand, without a task in between. It uses `Body.drain`, because Vapor 4's own body sequence stops the process for a request without a body. Vapor 4 does not limit streamed bodies, so `maxRecordSize` (by default the application's body limit) applies to each record, because a record is what is held in memory; Swift-JSON's limits bound the whole body. A record is encoded completely before its first byte is sent.
4. **`JSONStreaming` joins the target's dependencies**, a product of Swift-JSON and no new package. The minimum becomes Swift-JSON 2.1.0, the first version whose record readers apply the codec's interoperability policy.

## Consequences

- The conformance is retroactive: neither type belongs to this package. ADR 0002 avoided that for errors; here it is the feature itself. An application that declares `extension JSON: Content` has to remove its own declaration.
- A route behind the middleware parses the body a second time. `requireValid` in the route avoids that.
- A streamed response has sent its status before the first record, so a later failure can only cut the connection.
