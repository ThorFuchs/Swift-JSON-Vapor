# Typed content and context

Configure model conversion explicitly and preserve per-call ownership.

## Opt in before creating the application

```swift
import JSONVapor
import Vapor

func makeConfiguredApplication() throws -> Application {
    var content = ContentConfiguration.default()
    content.useJSONVapor(JSONVaporContentCoder())
    return try Application(services: .init(contentConfiguration: content))
}
```

The caller owns the returned application's lifecycle. Registration replaces only the `application/json` encoder/decoder mapping. Other media types, JSON:API registration and independent applications retain their own configuration.

## Declare the model's domain

```swift
import Foundation
import JSONVapor

struct Item: Codable, Equatable {
    let id: Int64
    let name: String
}

let codec = JSONVaporCodec()
let input = Data(#"{"id":9007199254740993,"name":"sample"}"#.utf8)
let item = try codec.decode(Item.self, from: input)
precondition(item.id == 9007199254740993)
```

An `Int64` can represent that particular integer; larger exact JSON numbers can exceed it. Finite `Float`/`Double` projection may round. Swift String-keyed dictionaries cannot represent every scalar-distinct JSON object domain. Typed conversion must fail or narrow according to the requested types; it is not a universal exact path.

The codec's default date policy is explicitly ISO-8601 and is not promised byte-for-byte identical to Foundation or Vapor formatting. Configure Date/Data strategies through the published Swift-JSON coding options when needed.

## Context and encoding atomicity

The codec copies coding options per call and merges supplied `userInfo`, with per-call values overriding configured defaults. Facades retain immutable configuration; they do not cache request-specific values. A caller-owned Sendable metadata object is not automatically deep-cloned.

The content coder finishes serialization and checks cancellation before appending to the supplied body and setting its JSON content type. Encoding failure preserves the prior body and headers. Successful encoding appends, as Vapor's `ContentEncoder` contract expects. Use <doc:ExactJSONAndHTTP> when no typed model is wanted.
