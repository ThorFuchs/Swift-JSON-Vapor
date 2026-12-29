# Exact JSON and HTTP

Keep complete exact JSON values separate from Swift model conversion.

## Parse and serialize

```swift
import Foundation
import JSON
import JSONVapor

let codec = JSONVaporCodec()
let value = try codec.parse(Data(#"{"large":9007199254740993,"fraction":0.1,"é":1,"e\u0301":2}"#.utf8))
let roundtrip = try codec.parse(codec.serialize(value))
precondition(value == roundtrip)
```

`parse` admits one complete strict document. Duplicate decoded keys, invalid UTF-8, unpaired surrogate escapes and trailing documents fail. Exact decimals retain mathematical identity, including values outside a model integer or finite binary floating-point domain. Canonically equivalent keys with different Unicode scalar sequences remain distinct.

Serialization can normalize whitespace, exponents and the spelling/sign of mathematical zero. Retain input `Data` separately if a signature, source map or audit requires byte identity.

## Route exact values

```swift
import JSONVapor
import Vapor

func registerExactEcho(on app: Application) {
    app.post("exact-echo") { request async throws -> JSONVaporResponse in
        let value = try await request.parseExactJSON()
        return JSONVaporResponse(value)
    }
}
```

`JSON` is also Vapor content, so the same route can use Vapor's own API:

```swift
import JSON
import JSONVapor
import Vapor

func registerContentEcho(on app: Application) {
    app.post("content-echo") { request async throws -> JSON in
        try await request.content.decode(JSON.self)
    }
}
```

`application/json` bodies then go through Swift-JSON even if the application did not call `useJSONVapor()`; if it did, the registered codec supplies the limits. As with other content, a request without a content type answers `415`. `[JSON]` and models with a `JSON` property use the registered coder, so call `useJSONVapor()` to keep those exact.

The request extension collects through Vapor's body abstraction before parsing with the codec's separate limits. The response serializes the complete value and checks cancellation before constructing its JSON response. Neither operation routes the value through a model or Foundation generic JSON graph.

If Swift-JSON rejects the body, `parseExactJSON` throws ``JSONVaporRequestError``: Vapor answers `413 Content Too Large` when the body exceeds the parser's `inputBytes` limit and `400 Bad Request` for syntax errors, duplicate keys and other parser limits. Transport limits stay with Vapor's body collection. See <doc:OfflineSchemaAndFailures> and <doc:ResourcesAndCancellation>.
