# Streaming records

Read and write many JSON values in one body without holding them all in memory.

## Read a streamed body

```swift
import JSONVapor
import Vapor

struct Event: Content {
    let id: Int
}

func registerImport(on app: Application) {
    app.post("events") { request async throws -> String in
        var highest = 0
        for try await event in request.jsonRecords(as: Event.self) {
            highest = max(highest, event.id)
        }
        return "Highest ID: \(highest)"
    }
}
```

Without `as:`, each record is an exact `JSON` value. The default format is NDJSON, one value per line; pass `format: .textSequence` for RFC 7464 `application/json-seq`.

The server reads the next part of the body only when the route asks for another record. Records before a malformed one have already reached the route when the error is thrown, so collect or stage them if the import must be all or nothing. A rejected record answers `400` and its reason names the record number, never its content.

## Limits

Vapor's body limit applies to each record rather than to the whole body, because one record is what is held in memory. A larger record answers `413`. Raise the limit for one route with `app.on(.post, "events", maxBodySize: "1mb")`. The codec's parser limits bound the whole body: `totalInputBytes`, `totalRecords` and `totalWorkUnits`.

## Stream a response

```swift
import JSON
import JSONVapor
import Vapor

func registerExport(on app: Application) {
    app.get("numbers") { _ in
        JSONVaporStreamResponse(AsyncStream<JSON> { stream in
            for number in 1...3 { stream.yield(["number": .number(JSONNumber(integer: number))]) }
            stream.finish()
        })
    }
}
```

Any `AsyncSequence` with `Encodable` elements works. Each record is encoded completely before its first byte is sent, and the next one is requested once the client accepted it.

The status is sent before the first record. If the sequence fails later, the connection closes without a regular end and the client sees a truncated answer. Check whatever can fail early before returning the response.
