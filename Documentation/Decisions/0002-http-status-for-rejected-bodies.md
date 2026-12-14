# ADR 0002: HTTP status for rejected request bodies

- Status: proposed on 2026-12-14
- Changes: the "host owns status codes" rule of the RC1 design

## Context

With Vapor's default coder, a malformed JSON body throws `DecodingError`, which Vapor maps to `400 Bad Request`. With JSONVapor, the same body threw Swift-JSON's `JSONFailure`, which is not an `AbortError`, so Vapor's default `ErrorMiddleware` answered `500 Internal Server Error`. The same happened for parser limits and for `JSONVaporSchemaError.invalid`. Opting in therefore turned client mistakes into server errors unless every host wrote its own error middleware.

## Decision

1. `Request.parseExactJSON(using:)` and the content decoder wrap a `JSONFailure` in the new public `JSONVaporRequestError`, an `AbortError` that keeps the original failure in `failure`.
2. Status codes: `413 Content Too Large` for the parser's `inputBytes` limit, `500` for invalid limit configuration, `400 Bad Request` for every other rejection.
3. `JSONVaporSchemaError` conforms to `AbortError` with `422 Unprocessable Content`.
4. Reasons name only the failure code or limit, never request bytes or schema details.
5. Schema compilation and evaluation failures, response writing failures and `CancellationError` are unchanged and stay server-side errors.

The wrapper type avoids a retroactive `AbortError` conformance on Swift-JSON's types, which would leak into every module that imports the adapter.

## Consequences

- Hosts get Vapor-like 4xx answers without extra code, in line with Vapor's default coder.
- Code that caught `JSONFailure` from `parseExactJSON` must now catch `JSONVaporRequestError` and read `failure`. This is a source-breaking change, acceptable before the first tag.
