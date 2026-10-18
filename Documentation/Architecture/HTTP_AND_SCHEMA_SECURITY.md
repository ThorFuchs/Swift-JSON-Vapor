# HTTP, schema, error and logging contracts

The **host** owns authentication, rate/size limits, HTTP status, middleware and logging. `JSONVapor` does not automatically leak schema internals or rejected request bytes. It exposes typed Swift-JSON errors; the public demo deliberately maps only JSON syntax to 400, JSON resource exhaustion to 413, and semantic schema invalidity to 422. All others propagate as operational exceptions to Vapor, not blanket client errors. Host policy must additionally cover network timeouts, streaming body collection failures and cancellation.

Vapor's default route body limit and Swift-JSON's finite JSON parser limit both apply; neither substitutes for the other. Header, cookie, session and authentication objects remain host-side; no automatic context injection to JSON metadata. Do not expose raw schema diagnostics to public API responses without a separate, redaction-reviewed opt-in envelope.

Schema compilation is synchronous at application preparation time, from a finite explicitly supplied document and registry. No DNS, file or HTTP resolution is implicitly triggered by a `$ref`. A false verdict is a valid, completed schema **rejection**; a thrown error means no completed verdict. Invalidity is never evidence that all requested evaluation work completed if the evaluator throws.

## Required HTTP tests

1. Valid JSON 200 and exact response media type.
2. Malformed syntax 400 with bounded fixed public error body.
3. Schema-invalid 422 without exposing schema text/user input.
4. Input/output/resource-limit exhaustion maps intentionally; no success body.
5. Cancellation after real work; no stale response cache/partial acceptance.
6. Concurrent request set with distinct secrets/headers; zero cross-request state transfer.
7. Header injection/replayed content-type; only `application/json` mapping changes.
8. Rejected JSON never included in app logs or default error descriptions.
9. Response body hash and status preserved under repeatable tests.
10. Transport collection limit precedes or complements parser limits; size errors distinct.

No PR shall claim safe untrusted HTTP deployment merely because parser unit tests pass. Test actual Vapor route transport and response boundaries under native Swift 6.4.
