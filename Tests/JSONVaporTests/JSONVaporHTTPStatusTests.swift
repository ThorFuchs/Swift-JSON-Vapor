// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import JSON
import JSONVapor
import Testing
import Vapor
import VaporTesting

private struct Item: Content {
    let id: Int
}

/// Rejected request bodies must reach the client as 4xx answers, as they do
/// with Vapor's default coder, and never as an internal server error.
@Suite("HTTP status of rejected request bodies")
struct JSONVaporHTTPStatusTests {
    private static let schema = try! JSONVaporSchema(source: #"{"type":"object","required":["id"]}"#)

    private func withRoutes(
        codec: JSONVaporCodec = .init(),
        _ body: (any TestClient) async throws -> Void
    ) async throws {
        var content = ContentConfiguration.default()
        content.useJSONVapor(JSONVaporContentCoder(codec: codec))
        let services = Application.ServiceConfiguration(contentConfiguration: content)
        try await withApp(services: services, configure: { app in
            app.post("typed") { req async throws -> Item in
                try await req.content.decode(Item.self)
            }
            app.post("exact") { req async throws -> JSONVaporResponse in
                JSONVaporResponse(try await req.parseExactJSON(using: codec), codec: codec)
            }
            app.post("validated") { req async throws -> JSONVaporResponse in
                let value = try await req.parseExactJSON(using: codec)
                try Self.schema.requireValid(value)
                return JSONVaporResponse(value, codec: codec)
            }
        }) { app in
            try await app.testing { client in try await body(client) }
        }
    }

    private func post(_ client: any TestClient, _ path: String, _ body: String) async throws -> HTTPResponse.Status {
        try await client.post(URI(path: path)) {
            $0.body = .init(string: body)
            $0.headers.contentType = .json
        }.status
    }

    @Test(arguments: ["typed", "exact", "validated"])
    func malformedBodyIsBadRequest(path: String) async throws {
        try await withRoutes { client throws in
            #expect(try await post(client, "/\(path)", #"{"id":1,}"#) == .badRequest)
            #expect(try await post(client, "/\(path)", #"{"id":1,"id":2}"#) == .badRequest)
        }
    }

    @Test(arguments: ["typed", "exact"])
    func bodyOverParserLimitIsContentTooLarge(path: String) async throws {
        var limits = JSONLimits.balanced
        limits[.inputBytes] = 8
        let codec = JSONVaporCodec(parsing: .init(limits: limits))
        try await withRoutes(codec: codec) { client throws in
            #expect(try await post(client, "/\(path)", #"{"id":123456789}"#) == .contentTooLarge)
        }
    }

    @Test func modelMismatchIsBadRequest() async throws {
        try await withRoutes { client throws in
            #expect(try await post(client, "/typed", #"{"id":"one"}"#) == .badRequest)
            #expect(try await post(client, "/typed", #"{"id":1e400}"#) == .badRequest)
        }
    }

    @Test func schemaRejectionIsUnprocessableContent() async throws {
        try await withRoutes { client throws in
            #expect(try await post(client, "/validated", #"{"name":"x"}"#) == .unprocessableContent)
            #expect(try await post(client, "/validated", #"{"id":1}"#) == .ok)
        }
    }
}
