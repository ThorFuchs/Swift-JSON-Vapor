# Offline schemas and failures

Compile a reusable public schema plan and distinguish a completed rejection from an operational failure.

```swift
import Foundation
import JSONVapor

let schema = try JSONVaporSchema(source: #"{"type":"integer","minimum":0}"#)
let value = try JSONVaporCodec().parse(Data("42".utf8))
let result = try schema.validate(value)
precondition(result.isValid)
try schema.requireValid(value)
```

Compile during application preparation and reuse the immutable `JSONVaporSchema`. Each evaluation has independent operation state. `validate` returns the public Swift-JSON result. `requireValid` throws `JSONVaporSchemaError.invalid` only after a completed false verdict.

Missing or invalid schema resources, evaluation limits and cancellation are thrown as Swift-JSON's own errors, not as `JSONVaporSchemaError.invalid`, so an operational failure never looks like a rejected request.

## Validate a group of routes

```swift
import JSONVapor
import Vapor

func registerProducts(on app: Application, schema: JSONVaporSchema) {
    let products = app.grouped(JSONVaporSchemaMiddleware(schema))
    products.post("products") { request async throws -> String in
        let value = try await request.parseExactJSON()
        return "\(value)"
    }
}
```

``JSONVaporSchemaMiddleware`` runs the route only for a body that matches the schema. A body whose content type is missing or not JSON answers `415`, so nothing gets past the check. Requests without a body pass, except `POST`, `PUT` and `PATCH`. The middleware collects the body, so do not put it in front of a route that streams.

## Admission and limits

`init(source:options:)` parses source with default balanced parser limits and admits the schema document with its default profile. Its schema options govern compilation and evaluation as separate operations. For explicit document admission policy, prepare a `JSONSchemaDocument` through public Swift-JSON APIs and use `init(document:options:)`.

Validation uses only resources declared offline. A schema reference never triggers a DNS, filesystem or HTTP lookup.

## HTTP status codes

Both adapter errors conform to Vapor's `AbortError`, so the default `ErrorMiddleware` answers them without extra code:

| Error | Status |
|---|---|
| ``JSONVaporRequestError`` for the parser's `inputBytes` limit | 413 Content Too Large |
| ``JSONVaporRequestError`` for syntax, duplicate keys, invalid UTF-8 and other parser limits | 400 Bad Request |
| `DecodingError` when the body does not fit the requested model | 400 Bad Request (Vapor's own mapping) |
| ``JSONVaporSchemaError/invalid`` | 422 Unprocessable Content |
| Body without a JSON content type behind ``JSONVaporSchemaMiddleware`` | 415 Unsupported Media Type |
| Schema compilation or evaluation failures, response writing failures | 500 Internal Server Error |

Reasons name only a failure code, never request bytes or schema details. A host that needs a different policy can catch ``JSONVaporRequestError`` and inspect its ``JSONVaporRequestError/failure``, or install its own `ErrorMiddleware`.
