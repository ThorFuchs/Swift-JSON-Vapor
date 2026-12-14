// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import JSONVapor
import Logging
import Synchronization
import Testing
import Vapor
import VaporTesting

// Vapor 4 content coders are process-global (`ContentConfiguration.global`),
// so every test that serves HTTP runs in this one serialized suite and
// restores the default configuration afterwards.

private struct Item: Content, Equatable {
    let id: Int
    let name: String
    let price: Double
    let tags: [String]
}

private func item(_ id: Int) -> Item {
    Item(id: id, name: "Widget \(id)", price: 9.99, tags: ["a", "b", "c"])
}

private func itemJSON(_ id: Int) -> String {
    "{\"id\":\(id),\"name\":\"Widget \(id)\",\"price\":9.99,\"tags\":[\"a\",\"b\",\"c\"]}"
}

private final class CapturedLogs: Sendable {
    let entries = Mutex<[String]>([])
    var text: String { entries.withLock { $0.joined(separator: "\n") } }
}

private struct CaptureHandler: LogHandler {
    let sink: CapturedLogs
    var logLevel: Logger.Level = .trace
    var metadata: Logger.Metadata = [:]
    subscript(metadataKey key: String) -> Logger.Metadata.Value? {
        get { metadata[key] }
        set { metadata[key] = newValue }
    }
    func log(event: LogEvent) {
        sink.entries.withLock { $0.append("\(event.level) \(event.message) \(event.metadata ?? [:]) \(metadata)") }
    }
}

private final class CoderCalls: Sendable {
    let encoded = Mutex<Int>(0)
    let decoded = Mutex<Int>(0)
}

/// Counts calls so that accidental use of another coder becomes visible.
private struct ObservedCoder: ContentEncoder, ContentDecoder {
    let encoder: any ContentEncoder
    let decoder: any ContentDecoder
    let calls: CoderCalls

    func encode<E: Encodable>(_ encodable: E, to body: inout ByteBuffer, headers: inout HTTPHeaders) throws {
        try encoder.encode(encodable, to: &body, headers: &headers)
        calls.encoded.withLock { $0 += 1 }
    }

    func decode<D: Decodable>(_ decodable: D.Type, from body: ByteBuffer, headers: HTTPHeaders) throws -> D {
        let value = try decoder.decode(decodable, from: body, headers: headers)
        calls.decoded.withLock { $0 += 1 }
        return value
    }
}

private let schema = try! JSONVaporSchema(source: #"{"type":"object","properties":{"count":{"type":"integer"}},"required":["count"],"additionalProperties":false,"description":"SCHEMA-SENTINEL"}"#)
private let recursiveSchema = try! JSONVaporSchema(source: ##"{"$ref":"#","description":"SCHEMA-SENTINEL"}"##)

private func withJSONVaporApp(
    content: ContentConfiguration? = nil,
    logs: CapturedLogs? = nil,
    _ test: (Application) async throws -> Void
) async throws {
    let previous = ContentConfiguration.global
    var configured = ContentConfiguration.default()
    configured.useJSONVapor()
    ContentConfiguration.global = content ?? configured
    defer { ContentConfiguration.global = previous }

    let app = try await Application.make(.testing)
    if let logs { app.logger = Logger(label: "JSONVaporTests") { _ in CaptureHandler(sink: logs) } }
    do {
        routes(app)
        try await test(app)
    } catch {
        try? await app.asyncShutdown()
        throw error
    }
    try await app.asyncShutdown()
}

private func routes(_ app: Application) {
    var smallInput = JSONLimits.balanced
    smallInput[.inputBytes] = 8
    let smallInputCodec = JSONVaporCodec(parsing: .init(limits: smallInput))
    var tinyOutput = JSONLimits.balanced
    tinyOutput[.outputBytes] = 1
    let tinyOutputCodec = JSONVaporCodec(writing: .init(limits: tinyOutput))

    app.get("exact") { _ async throws -> JSONVaporResponse in
        JSONVaporResponse(try JSONVaporCodec().parse(Data(#"{"n":9007199254740993,"fraction":0.1}"#.utf8)))
    }
    app.post("echo") { req async throws -> JSONVaporResponse in
        JSONVaporResponse(try await req.parseExactJSON())
    }
    app.post("validated") { req async throws -> JSONVaporResponse in
        let value = try await req.parseExactJSON()
        try schema.requireValid(value)
        return JSONVaporResponse(value)
    }
    app.post("operational") { req async throws -> JSONVaporResponse in
        let value = try await req.parseExactJSON()
        try recursiveSchema.requireValid(value)
        return JSONVaporResponse(value)
    }
    app.post("small-input") { req async throws -> JSONVaporResponse in
        JSONVaporResponse(try await req.parseExactJSON(using: smallInputCodec))
    }
    app.get("tiny-output") { _ async throws -> JSONVaporResponse in
        JSONVaporResponse(.boolean(true), codec: tinyOutputCodec)
    }
    app.get("item") { _ in item(1) }
    app.get("items") { _ in (0..<100).map(item) }
    app.post("item") { req async throws -> Item in
        try req.content.decode(Item.self)
    }
    app.post("items") { req async throws -> [Item] in
        try req.content.decode([Item].self)
    }
    app.get("cancel") { req async throws -> JSONVaporResponse in
        withUnsafeCurrentTask { $0?.cancel() }
        return JSONVaporResponse(try await req.parseExactJSON())
    }
}

private func post(_ app: Application, _ path: String, _ body: String) async throws -> TestingHTTPResponse {
    try await app.testing().sendRequest(.POST, path, headers: ["Content-Type": "application/json"],
                                        body: ByteBuffer(string: body))
}

private func sendsJSON(_ response: TestingHTTPResponse) -> Bool {
    response.headers.contentType?.type == "application" && response.headers.contentType?.subType == "json"
}

@Suite("Vapor 4 HTTP integration", .serialized)
struct JSONVaporHTTPTests {
    @Test func exactGetAndEcho() async throws {
        try await withJSONVaporApp { app throws in
            let exact = try await app.testing().sendRequest(.GET, "exact")
            #expect(exact.status == .ok)
            #expect(sendsJSON(exact))
            let value = try JSONVaporCodec().parse(Data(exact.body.readableBytesView))
            #expect(try value.objectValue?["n"]?.numberValue?.numericText() == "9007199254740993")

            let input = "{\"n\":9007199254740993,\"precise\":0.1,\"é\":1,\"e\u{301}\":2}"
            let echo = try await post(app, "echo", input)
            #expect(echo.status == .ok)
            #expect(try JSONVaporCodec().parse(Data(echo.body.readableBytesView)) == JSONVaporCodec().parse(Data(input.utf8)))
        }
    }

    @Test(arguments: [("echo", #"{"id":1,}"#), ("echo", #"{"id":1,"id":2}"#), ("validated", #"{"count":1} trailing"#), ("item", #"{"id":1,}"#)])
    func malformedBodyIsBadRequest(path: String, body: String) async throws {
        try await withJSONVaporApp { app throws in
            #expect(try await post(app, path, body).status == .badRequest)
        }
    }

    @Test func modelMismatchIsBadRequest() async throws {
        try await withJSONVaporApp { app throws in
            #expect(try await post(app, "item", #"{"id":"one","name":"x","price":1,"tags":[]}"#).status == .badRequest)
            #expect(try await post(app, "item", #"{"id":1,"name":"x","price":1e400,"tags":[]}"#).status == .badRequest)
        }
    }

    @Test func statusCodesAndConfidentiality() async throws {
        let logs = CapturedLogs()
        try await withJSONVaporApp(logs: logs) { app throws in
            let cases: [(String, String, HTTPResponseStatus)] = [
                ("echo", #"{"secret":"BODY-SENTINEL"} trailing"#, .badRequest),
                ("validated", #"{"count":"BODY-SENTINEL"}"#, .unprocessableEntity),
                ("validated", #"{"count":9007199254740993}"#, .ok),
                ("small-input", #"{"secret":"BODY-SENTINEL"}"#, .payloadTooLarge),
                ("operational", "null", .internalServerError),
            ]
            for (path, body, status) in cases {
                let response = try await post(app, path, body)
                #expect(response.status == status, "\(path)")
                let text = response.body.string
                #expect(!["BODY-SENTINEL", "SCHEMA-SENTINEL"].contains { text.contains($0) })
            }
            #expect(try await app.testing().sendRequest(.GET, "tiny-output").status == .internalServerError)
        }
        #expect(!["BODY-SENTINEL", "SCHEMA-SENTINEL"].contains { logs.text.contains($0) })
    }

    @Test func concurrentRequestsStayIndependent() async throws {
        try await withJSONVaporApp { app throws in
            try await withThrowingTaskGroup(of: Void.self) { group in
                for i in 0..<16 {
                    group.addTask { () throws in
                        let input = "{\"n\":\(9007199254740993 + i),\"owner\":\"request-\(i)\"}"
                        let response = try await post(app, "echo", input)
                        #expect(response.status == .ok)
                        #expect(try JSONVaporCodec().parse(Data(response.body.readableBytesView)) == JSONVaporCodec().parse(Data(input.utf8)))
                    }
                }
                group.addTask { () throws in
                    #expect(try await post(app, "validated", #"{"count":"x"}"#).status == .unprocessableEntity)
                }
                try await group.waitForAll()
            }
        }
    }

    @Test func cancelledRequestCannotSucceed() async throws {
        try await withJSONVaporApp { app throws in
            let succeeded = try await Task {
                do {
                    return try await app.testing().sendRequest(.GET, "cancel").status == .ok
                } catch is CancellationError {
                    return false
                }
            }.value
            #expect(!succeeded)
            #expect(try await app.testing().sendRequest(.GET, "exact").status == .ok)
        }
    }

    @Test(arguments: [false, true])
    func typedContentWithDefaultAndJSONVaporCoders(useJSONVapor: Bool) async throws {
        var config = ContentConfiguration.default()
        if useJSONVapor { config.useJSONVapor() }
        let encoder = try config.requireEncoder(for: .json)
        let decoder = try config.requireDecoder(for: .json)
        #expect((encoder is JSONVaporContentCoder) == useJSONVapor)
        #expect((decoder is JSONVaporContentCoder) == useJSONVapor)
        #expect(try !(config.requireDecoder(for: .jsonAPI) is JSONVaporContentCoder))

        let calls = CoderCalls()
        let observed = ObservedCoder(encoder: encoder, decoder: decoder, calls: calls)
        config.use(encoder: observed, for: .json)
        config.use(decoder: observed, for: .json)
        let items = (0..<100).map(item)
        let array = "[" + (0..<100).map(itemJSON).joined(separator: ",") + "]"

        try await withJSONVaporApp(content: config) { app throws in
            func expectBody<T: Decodable & Equatable>(_ response: TestingHTTPResponse, _ expected: T) throws {
                #expect(response.status == .ok)
                #expect(sendsJSON(response))
                // Independent oracle: a fresh Foundation decoder, not the configured coder.
                #expect(try Foundation.JSONDecoder().decode(T.self, from: Data(response.body.readableBytesView)) == expected)
            }
            try expectBody(try await app.testing().sendRequest(.GET, "item"), item(1))
            try expectBody(try await app.testing().sendRequest(.GET, "items"), items)
            try expectBody(try await post(app, "item", itemJSON(1)), item(1))
            try expectBody(try await post(app, "items", array), items)
        }
        #expect(calls.encoded.withLock { $0 } == 4)
        #expect(calls.decoded.withLock { $0 } == 2)
    }
}
