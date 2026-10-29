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

The request extension collects through Vapor's body abstraction before parsing with the codec's separate limits. The response serializes the complete value and checks cancellation before constructing its JSON response. Neither operation routes the value through a model or Foundation generic JSON graph.

This minimal registration fragment leaves transport limits and error/status/redaction policy to the host. Use the repository's separate demo when qualifying real HTTP failures and concurrency. A syntax error and an operational resource failure must not be collapsed into the same verdict. See <doc:ResourcesAndCancellation> and <doc:OfflineSchemaAndFailures>.
