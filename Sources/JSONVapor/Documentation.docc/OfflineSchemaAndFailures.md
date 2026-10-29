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

Missing/invalid schema resources, evaluation exhaustion, cancellation and other thrown failures are not ordinary schema invalidity. Preserve the typed error boundary; a catch-all conversion to 400 or 422 conceals operational failures.

## Admission and limits

`init(source:options:)` parses source with default balanced parser limits and admits the schema document with its default profile. Its schema options govern compilation and evaluation as separate operations. For explicit document admission policy, prepare a `JSONSchemaDocument` through public Swift-JSON APIs and use `init(document:options:)`.

Validation uses offline declared resources. No implicit DNS, filesystem or HTTP lookup is triggered by a schema reference. A new external schema-loading API is outside RC1.

## Safe host errors

The adapter does not select HTTP status codes or log rejected data. The demo maps completed invalidity to a bounded 422 body, syntax to 400, client input budgets to 413 and operational schema/model/output failures to server errors. Those are host policy choices, not automatic codec behavior.

Public failures and logs must not echo request bytes, secret headers, arbitrary schema details or an arbitrary error description. Keep compilation at startup and apply <doc:ResourcesAndCancellation> at request boundaries.
