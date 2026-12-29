// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import JSON
import JSONVapor
import Synchronization
import Testing
import Vapor
import VaporTesting

private struct Event: Content, Equatable {
    let id: Int
    let at: Date
}

private struct SourceFailure: Error {}

@Suite("Streamed JSON records")
struct JSONVaporStreamingTests {
    private static let exact = #"{"id":9007199254740993,"price":0.1000000000000000000000000000000000000000001}"#

    private func withRoutes(
        _ method: Application.Method = .inMemory, configure: @escaping (Application) -> Void,
        _ body: (any TestClient) async throws -> Void
    ) async throws {
        try await withApp(configure: { app in configure(app) }) { app in
            try await app.testing(method) { client in try await body(client) }
        }
    }

    /// Echoes the records it reads as an array, so errors still reach the error middleware.
    private func addCollector(_ app: Application, format: JSONVaporRecordFormat = .ndjson, codec: JSONVaporCodec = .init()) {
        app.post("collect") { req async throws -> JSON in
            var records: [JSON] = []
            for try await record in req.jsonRecords(format: format, using: codec) { records.append(record) }
            return .array(records)
        }
    }

    private func post(_ client: any TestClient, _ body: String) async throws -> ClientResponse {
        try await client.post("/collect") { $0.body = .init(string: body) }
    }

    @Test(arguments: [false, true])
    func readsExactRecords(live: Bool) async throws {
        try await withRoutes(live ? .running : .inMemory, configure: { addCollector($0) }) { client throws in
            #expect(try await post(client, "\(Self.exact)\n[]\r\n1").body.string() == "[\(Self.exact),[],1]")
            #expect(try await post(client, "").body.string() == "[]")
        }
    }

    @Test func readsTextSequences() async throws {
        try await withRoutes(configure: { addCollector($0, format: .textSequence) }) { client throws in
            #expect(try await post(client, "\u{1E}{\"a\":\n1}\n\u{1E}2\n").body.string() == #"[{"a":1},2]"#)
            #expect(try await post(client, "1\n").status == .badRequest)
        }
    }

    @Test func decodesModelsWithTheCodecsStrategies() async throws {
        try await withRoutes(configure: { app in
            app.post("collect") { req async throws -> String in
                var ids: [Int] = []
                for try await event in req.jsonRecords(as: Event.self) {
                    #expect(event.at == Date(timeIntervalSince1970: 0))
                    ids.append(event.id)
                }
                return "\(ids)"
            }
        }) { client throws in
            let line = #"{"id":1,"at":"1970-01-01T00:00:00Z"}"#
            #expect(try await post(client, "\(line)\n\(line)\n").body.string() == "[1, 1]")
            #expect(try await post(client, "\(line)\n{\"id\":\"x\"}\n").status == .badRequest)
        }
    }

    @Test func rejectionsNameTheRecord() async throws {
        try await withRoutes(configure: { addCollector($0) }) { client throws in
            let response = try await post(client, "1\n{\"a\":1,\"a\":2}\n3\n")
            #expect(response.status == .badRequest)
            #expect(try await response.body.string()?.contains("(duplicateKey) in record 2.") == true)
        }
    }

    @Test func iteratorEndsAfterAnError() async throws {
        let request = Request(method: .post, collectedBody: Data("1\n{\n3\n".utf8))
        var iterator = request.jsonRecords().makeAsyncIterator()
        #expect(try await iterator.next() == 1)
        await #expect(throws: JSONVaporRequestError.self) { try await iterator.next() }
        #expect(try await iterator.next() == nil)
    }

    @Test(arguments: [false, true])
    func bodyLimitAppliesPerRecord(live: Bool) async throws {
        try await withRoutes(live ? .running : .inMemory, configure: { app in
            app.routes.defaultMaxBodySize = "1kb"
            addCollector(app)
        }) { client throws in
            // Far more than the limit in total, in one collected or several live chunks.
            let line = "\"\(String(repeating: "x", count: 1000))\"\n"
            let accepted = try await post(client, String(repeating: line, count: 300))
            #expect(accepted.status == .ok)
            #expect(try await post(client, "\"\(String(repeating: "x", count: 1100))\"\n").status == .contentTooLarge)
        }
    }

    @Test func interoperabilityPolicyApplies() async throws {
        let codec = JSONVaporCodec(parsing: .init(interoperability: .iJSON))
        try await withRoutes(configure: { addCollector($0, codec: codec) }) { client throws in
            #expect(try await post(client, "9007199254740993\n").status == .badRequest)
        }
    }

    @Test(arguments: [false, true])
    func writesRecords(live: Bool) async throws {
        try await withRoutes(live ? .running : .inMemory, configure: { app in
            let values = AsyncStream<JSON> { stream in
                stream.yield(try! JSONVaporCodec().parse(Data(Self.exact.utf8)))
                stream.yield(["text": "a\nb"])
                stream.finish()
            }
            app.get("events") { _ in
                JSONVaporStreamResponse(values, codec: .init(writing: .init(indentation: 2)))
            }
        }) { client throws in
            let response = try await client.get("/events")
            #expect(response.headers[.contentType] == "application/x-ndjson")
            #expect(try await response.body.string() == "\(Self.exact)\n{\"text\":\"a\\u000ab\"}\n")
        }
    }

    @Test func writesTextSequences() async throws {
        try await withRoutes(configure: { app in
            app.get("events") { _ in
                let models = AsyncStream<Event> { $0.yield(Event(id: 1, at: Date(timeIntervalSince1970: 0))); $0.finish() }
                return JSONVaporStreamResponse(models, format: .textSequence)
            }
        }) { client throws in
            let response = try await client.get("/events")
            #expect(response.headers[.contentType] == "application/json-seq")
            #expect(try await response.body.string() == "\u{1E}{\"id\":1,\"at\":\"1970-01-01T00:00:00.000Z\"}\n")
        }
    }

    /// Each side waits for the other, so this only finishes if records travel one by one.
    @Test(.timeLimit(.minutes(1)))
    func recordsTravelOneByOne() async throws {
        let (acknowledged, acknowledge) = AsyncStream<Void>.makeStream()
        try await withRoutes(.running, configure: { app in
            app.post("collect") { req async throws -> JSON in
                var count = 0
                for try await _ in req.jsonRecords() { count += 1; acknowledge.yield() }
                return ["count": JSON.number(JSONNumber(integer: count))]
            }
        }) { client throws in
            let response = try await client.post("/collect") {
                $0.body = .init(stream: { writer in
                    var acknowledgements = acknowledged.makeAsyncIterator()
                    for _ in 0..<3 {
                        try await writer.write("{}\n")
                        await acknowledgements.next()
                    }
                })
            }
            #expect(try await response.body.string() == #"{"count":3}"#)
        }
    }

    @Test func failingSourceNeverLooksComplete() async throws {
        try await withRoutes(.running, configure: { app in
            app.get("events") { _ in
                JSONVaporStreamResponse(AsyncThrowingStream<JSON, any Error> { stream in
                    stream.yield(1)
                    stream.finish(throwing: SourceFailure())
                })
            }
        }) { client throws in
            await #expect(throws: (any Error).self) {
                _ = try await client.get("/events").body.string()
            }
        }
    }
}
