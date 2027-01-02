// SPDX-License-Identifier: Apache-2.0
import AsyncHTTPClient
import Foundation
import JSON
import JSONVapor
import NIOCore
import Synchronization
import Testing
import Vapor

private struct Product: Content { let id: Int }
private struct Event: Content { let id: Int; let at: Date }
private struct SourceFailure: Error {}

private let exact = #"{"id":9007199254740993,"price":0.1000000000000000000000000000000000000000001}"#

/// Sends requests to a running server, so bodies really arrive as a stream.
private struct LiveClient {
    let base: String
    let http: HTTPClient

    func send(_ method: HTTPMethod, _ path: String, _ body: HTTPClientRequest.Body? = nil,
              type: String? = "application/json") async throws -> (status: HTTPStatus, type: String?, body: String) {
        var request = HTTPClientRequest(url: "\(base)/\(path)")
        request.method = method
        request.body = body
        if let type { request.headers.replaceOrAdd(name: "content-type", value: type) }
        let response = try await http.execute(request, timeout: .seconds(20))
        let bytes = try await response.body.collect(upTo: 4 << 20)
        return (response.status, response.headers.first(name: "content-type"), String(buffer: bytes))
    }
}

private func withServer(
    _ content: ContentConfiguration = .default(), configure: (Application) throws -> Void,
    _ test: (LiveClient) async throws -> Void
) async throws {
    try await withJSONVaporApp(content: content) { app in
        try configure(app)
        try await app.asyncBoot()
        try await app.server.start(address: .hostname("127.0.0.1", port: 0))
        do {
            let port = try #require(app.http.server.shared.localAddress?.port)
            try await test(LiveClient(base: "http://127.0.0.1:\(port)", http: app.http.client.shared))
        } catch {
            await app.server.shutdown()
            throw error
        }
        await app.server.shutdown()
    }
}

// Part of the serialized suite, because Vapor 4's content configuration is global.
extension JSONVaporHTTPTests {
    // MARK: JSON as content

    @Test(arguments: [true, false])
    func contentStaysExact(registered: Bool) async throws {
        var content = ContentConfiguration.default()
        if registered { content.useJSONVapor() }
        try await withServer(content, configure: { app in
            app.post("content") { req async throws -> JSON in try req.content.decode(JSON.self) }
            app.post("protocol") { req async throws -> JSON in try await JSON.decodeRequest(req) }
            app.post("future") { req -> EventLoopFuture<JSON> in JSON.decodeRequest(req) }
            app.get("literal") { _ -> JSON in ["ok": true] }
        }) { client throws in
            for path in ["content", "protocol", "future"] {
                let response = try await client.send(.POST, path, .bytes(ByteBuffer(string: exact)))
                #expect(response.body == exact)
                #expect(response.type == "application/json; charset=utf-8")
                #expect(try await client.send(.POST, path, .bytes(ByteBuffer(string: #"{"a":1,"a":2}"#))).status == .badRequest)
                #expect(try await client.send(.POST, path, .bytes(ByteBuffer(string: "{}")), type: nil).status == .unsupportedMediaType)
            }
            #expect(try await client.send(.GET, "literal").body == #"{"ok":true}"#)
        }
    }

    // MARK: Schema middleware

    @Test func middlewareLetsOnlyValidBodiesThrough() async throws {
        let calls = Mutex(0)
        let schema = try JSONVaporSchema(source: #"{"type":"object","required":["id"]}"#)
        try await withServer(configure: { app in
            let group = app.grouped(JSONVaporSchemaMiddleware(schema, maxBodySize: 64))
            group.get("products") { _ in "list" }
            group.post("products") { req async throws -> String in
                "reached \(try req.content.decode(Product.self).id)"
            }
        }) { client throws in
            func post(_ body: String, type: String? = "application/json") async throws -> HTTPStatus {
                let response = try await client.send(.POST, "products", .bytes(ByteBuffer(string: body)), type: type)
                if response.body.hasPrefix("reached") { calls.withLock { $0 += 1 } }
                return response.status
            }
            #expect(try await post(#"{"id":7}"#) == .ok)
            #expect(try await post(#"{"id":7}"#, type: "application/vnd.api+json") == .ok)
            #expect(calls.withLock { $0 } == 2)
            #expect(try await post(#"{"name":"x"}"#) == .unprocessableEntity)
            #expect(try await post(#"{"id":1,"id":2}"#) == .badRequest)
            #expect(try await post("") == .badRequest)
            #expect(try await post("id=1", type: "application/x-www-form-urlencoded") == .unsupportedMediaType)
            #expect(try await post(#"{"id":7}"#, type: nil) == .unsupportedMediaType)
            #expect(try await post(#"{"id":7,"text":"\#(String(repeating: "x", count: 100))"}"#) == .payloadTooLarge)
            #expect(calls.withLock { $0 } == 2)
            #expect(try await client.send(.GET, "products", type: nil).body == "list")
        }
    }

    // MARK: Streaming

    private func collector(_ app: Application, _ format: JSONVaporRecordFormat = .ndjson, body: HTTPBodyStreamStrategy = .stream) {
        app.on(.POST, "collect", body: body) { req async throws -> JSON in
            var records: [JSON] = []
            for try await record in req.jsonRecords(format: format) { records.append(record) }
            return .array(records)
        }
    }

    @Test(arguments: [true, false])
    func readsRecords(streamed: Bool) async throws {
        try await withServer(configure: { collector($0, body: streamed ? .stream : .collect) }) { client throws in
            let response = try await client.send(.POST, "collect", .bytes(ByteBuffer(string: "\(exact)\n[]\r\n1")))
            #expect(response.body == "[\(exact),[],1]")
            let rejected = try await client.send(.POST, "collect", .bytes(ByteBuffer(string: "1\n{\"a\":1,\"a\":2}\n")))
            #expect(rejected.status == .badRequest)
            #expect(rejected.body.contains("(duplicateKey) in record 2."))
        }
    }

    /// Vapor 4's own body sequence stops the process here.
    @Test func requestWithoutABodyHasNoRecords() async throws {
        try await withServer(configure: { collector($0) }) { client throws in
            #expect(try await client.send(.POST, "collect").body == "[]")
        }
    }

    @Test func readsTextSequences() async throws {
        try await withServer(configure: { collector($0, .textSequence) }) { client throws in
            let response = try await client.send(.POST, "collect", .bytes(ByteBuffer(string: "\u{1E}{\"a\":\n1}\n\u{1E}2\n")))
            #expect(response.body == #"[{"a":1},2]"#)
        }
    }

    @Test func recordLimitAppliesPerRecord() async throws {
        try await withServer(configure: { app in
            app.routes.defaultMaxBodySize = "1kb"
            collector(app)
        }) { client throws in
            let line = "\"\(String(repeating: "x", count: 1000))\"\n"
            let accepted = try await client.send(.POST, "collect", .bytes(ByteBuffer(string: String(repeating: line, count: 2000))))
            #expect(accepted.status == .ok)
            #expect(accepted.body.utf8.count > 2_000_000)
            let long = "\"\(String(repeating: "x", count: 1100))\"\n"
            #expect(try await client.send(.POST, "collect", .bytes(ByteBuffer(string: long))).status == .payloadTooLarge)
        }
    }

    @Test func routeMayStopReadingEarly() async throws {
        try await withServer(configure: { app in
            app.on(.POST, "first", body: .stream) { req async throws -> JSON in
                for try await record in req.jsonRecords() { return record }
                return .null
            }
        }) { client throws in
            let body = "1\n" + String(repeating: "2\n", count: 500_000)
            #expect(try await client.send(.POST, "first", .bytes(ByteBuffer(string: body))).body == "1")
            #expect(try await client.send(.POST, "first", .bytes(ByteBuffer(string: "3\n"))).body == "3")
        }
    }

    /// Each side waits for the other, so this only finishes if records travel one by one.
    @Test(.timeLimit(.minutes(1)))
    func recordsTravelOneByOne() async throws {
        let (acknowledged, acknowledge) = AsyncStream<Void>.makeStream()
        try await withServer(configure: { app in
            app.on(.POST, "count", body: .stream) { req async throws -> JSON in
                var count = 0
                for try await _ in req.jsonRecords() { count += 1; acknowledge.yield() }
                return ["count": .number(JSONNumber(integer: count))]
            }
        }) { client throws in
            let lines = AsyncStream<ByteBuffer> { stream in
                Task {
                    var acknowledgements = acknowledged.makeAsyncIterator()
                    for _ in 0..<3 {
                        stream.yield(ByteBuffer(string: "{}\n"))
                        await acknowledgements.next()
                    }
                    stream.finish()
                }
            }
            #expect(try await client.send(.POST, "count", .stream(lines, length: .unknown)).body == #"{"count":3}"#)
        }
    }

    @Test func writesRecords() async throws {
        try await withServer(configure: { app in
            app.get("lines") { _ async throws in
                let value = try JSONVaporCodec().parse(Data(exact.utf8))
                return JSONVaporStreamResponse(AsyncStream<JSON> { $0.yield(value); $0.yield([1, 2]); $0.finish() },
                                               codec: .init(writing: .init(indentation: 2)))
            }
            app.get("sequence") { _ async in
                JSONVaporStreamResponse(AsyncStream<Event> {
                    $0.yield(Event(id: 1, at: Date(timeIntervalSince1970: 0))); $0.finish()
                }, format: .textSequence)
            }
            app.get("broken") { _ async in
                JSONVaporStreamResponse(AsyncThrowingStream<JSON, any Error> { $0.yield(1); $0.finish(throwing: SourceFailure()) })
            }
        }) { client throws in
            let lines = try await client.send(.GET, "lines")
            #expect(lines.type == "application/x-ndjson")
            #expect(lines.body == "\(exact)\n[1,2]\n")
            let sequence = try await client.send(.GET, "sequence")
            #expect(sequence.type == "application/json-seq")
            #expect(sequence.body == "\u{1E}{\"id\":1,\"at\":\"1970-01-01T00:00:00.000Z\"}\n")
            await #expect(throws: (any Error).self) { try await client.send(.GET, "broken") }
        }
    }
}
