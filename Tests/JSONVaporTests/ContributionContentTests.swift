// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import JSONVapor
import Synchronization
import Testing
import Vapor
import VaporTesting

// These are functional controls for the public Content pipeline, not timed
// benchmarks. Match the shape of Vapor's current Item/SmallPayload fixtures.
private struct ContributionItem: Content, Equatable {
    let id: Int
    let name: String
    let price: Double
    let tags: [String]
}

private struct ContributionSmall: Content, Equatable {
    let name: String
}

private final class ContributionCalls: Sendable {
    let encoded = Mutex<Int>(0)
    let decoded = Mutex<Int>(0)
}

// Test-only decorator. No instrumentation enters the shipping adapter or any
// future timed path. Counts make accidental default-coder use visible.
private struct ObservedContributionCoder: ContentEncoder, ContentDecoder {
    let encoder: any ContentEncoder
    let decoder: any ContentDecoder
    let calls: ContributionCalls

    func encode(_ encodable: some Encodable, to body: inout Data,
                headers: inout HTTPFields, userInfo: [CodingUserInfoKey: any Sendable]) throws {
        try encoder.encode(encodable, to: &body, headers: &headers, userInfo: userInfo)
        calls.encoded.withLock { $0 += 1 }
    }

    func decode<Model: Decodable>(_ decodable: Model.Type, from body: Data,
                                  headers: HTTPFields, userInfo: [CodingUserInfoKey: any Sendable]) throws -> Model {
        let value = try decoder.decode(decodable, from: body, headers: headers, userInfo: userInfo)
        calls.decoded.withLock { $0 += 1 }
        return value
    }
}

private func contributionItem(_ id: Int) -> ContributionItem {
    ContributionItem(id: id, name: "Widget \(id)", price: 9.99, tags: ["a", "b", "c"])
}

private func contributionInput(_ id: Int) -> String {
    "{\"id\":\(id),\"name\":\"Widget \(id)\",\"price\":9.99,\"tags\":[\"a\",\"b\",\"c\"]}"
}

private func requireContributionResponse<Model: Decodable & Equatable>(
    _ response: ClientResponse, expected: Model
) async throws {
    #expect(response.status == .ok)
    #expect(response.headers.contentType == .json)
    let text = try await response.body.requireString()
    if let length = response.headers[.contentLength] {
        #expect(Int(length) == text.utf8.count)
    }
    // The client never uses its configured application coder for the oracle.
    // Decode the complete body using a fresh Foundation decoder and compare
    // with independently constructed expected models, not a peer roundtrip.
    let actual = try Foundation.JSONDecoder().decode(Model.self, from: Data(text.utf8))
    #expect(actual == expected)
}

private func exerciseContributionContent(useSwiftJSON: Bool) async throws {
    var config = ContentConfiguration.default()
    if useSwiftJSON { config.useJSONVapor() }
    let encoder = try config.requireEncoder(for: .json)
    let decoder = try config.requireDecoder(for: .json)
    #expect((encoder is JSONVaporContentCoder) == useSwiftJSON)
    #expect((decoder is JSONVaporContentCoder) == useSwiftJSON)
    if !useSwiftJSON {
        #expect(encoder is Foundation.JSONEncoder)
        #expect(decoder is Foundation.JSONDecoder)
    }
    #expect(try !(config.requireEncoder(for: .jsonAPI) is JSONVaporContentCoder))
    #expect(try !(config.requireDecoder(for: .jsonAPI) is JSONVaporContentCoder))

    let calls = ContributionCalls()
    let observed = ObservedContributionCoder(encoder: encoder, decoder: decoder, calls: calls)
    config.use(encoder: observed, for: .json)
    config.use(decoder: observed, for: .json)
    let services = Application.ServiceConfiguration(contentConfiguration: config)
    let items = (0..<100).map(contributionItem)
    let array = Data(("[" + (0..<100).map(contributionInput).joined(separator: ",") + "]").utf8)

    try await withApp(services: services, configure: { app in
        app.get("item") { _ in contributionItem(1) }
        app.get("items") { _ in items }
        app.post("small") { req async throws -> ContributionSmall in
            try await req.content.decode(ContributionSmall.self)
        }
        app.post("item") { req async throws -> ContributionItem in
            try await req.content.decode(ContributionItem.self)
        }
        app.post("items") { req async throws -> [ContributionItem] in
            try await req.content.decode([ContributionItem].self)
        }
    }) { app in
        try await app.testing { client in
            let single = try await client.get("/item")
            try await requireContributionResponse(single, expected: contributionItem(1))
            let many = try await client.get("/items")
            try await requireContributionResponse(many, expected: items)
            let small = try await client.post("/small") {
                $0.body = .init(data: Data(#"{"name":"Vapor"}"#.utf8))
                $0.headers.contentType = .json
            }
            try await requireContributionResponse(small, expected: ContributionSmall(name: "Vapor"))
            let item = try await client.post("/item") {
                $0.body = .init(data: Data(contributionInput(1).utf8))
                $0.headers.contentType = .json
            }
            try await requireContributionResponse(item, expected: contributionItem(1))
            let echoed = try await client.post("/items") {
                $0.body = .init(data: array)
                $0.headers.contentType = .json
            }
            try await requireContributionResponse(echoed, expected: items)
        }
    }
    #expect(calls.encoded.withLock { $0 } == 5)
    #expect(calls.decoded.withLock { $0 } == 3)
}

@Suite("Typed content with default and JSONVapor coders")
struct ContributionContentTests {
    @Test func foundationContent() async throws {
        try await exerciseContributionContent(useSwiftJSON: false)
    }

    @Test func swiftJSONContent() async throws {
        try await exerciseContributionContent(useSwiftJSON: true)
    }
}
