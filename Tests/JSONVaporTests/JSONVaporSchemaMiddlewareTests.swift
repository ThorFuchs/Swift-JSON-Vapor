// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import JSON
import JSONVapor
import Synchronization
import Testing
import Vapor
import VaporTesting

private struct Product: Content { let id: Int }

@Suite("Schema validation middleware")
struct JSONVaporSchemaMiddlewareTests {
    private final class Calls: Sendable { let count = Mutex(0) }

    /// Runs `body` and checks how many requests got past the middleware.
    private func withRoutes(
        maxBodySize: BodySizeLimit = .default, reaching expected: Int, method: Application.Method = .inMemory,
        _ body: (any TestClient) async throws -> Void
    ) async throws {
        let calls = Calls()
        let schema = try JSONVaporSchema(source: #"{"type":"object","required":["id"]}"#)
        try await withApp(configure: { app in
            let group = app.grouped(JSONVaporSchemaMiddleware(schema, maxBodySize: maxBodySize))
            group.get("products") { _ in calls.count.withLock { $0 += 1 }; return "list" }
            group.delete("products") { _ in calls.count.withLock { $0 += 1 }; return "gone" }
            group.post("products") { req async throws -> Product in
                calls.count.withLock { $0 += 1 }
                return try await req.content.decode(Product.self)
            }
        }) { app in
            try await app.testing(method) { client in try await body(client) }
        }
        #expect(calls.count.withLock { $0 } == expected)
    }

    private func send(
        _ client: any TestClient, _ body: String, method: HTTPRequest.Method = .post, type: HTTPMediaType? = .json
    ) async throws -> HTTPResponse.Status {
        try await client.send(method, to: "/products") {
            $0.body = .init(string: body)
            $0.headers.contentType = type
        }.status
    }

    @Test(arguments: [false, true])
    func validBodiesReachTheRoute(live: Bool) async throws {
        try await withRoutes(reaching: 1, method: live ? .running : .inMemory) { client throws in
            #expect(try await send(client, #"{"id":7}"#) == .ok)
        }
    }

    @Test func rejectedBodiesNeverReachTheRoute() async throws {
        try await withRoutes(reaching: 0) { client throws in
            #expect(try await send(client, #"{"name":"x"}"#) == .unprocessableContent)
            #expect(try await send(client, #"{"id":1,"id":2}"#) == .badRequest)
            #expect(try await send(client, "") == .badRequest)
            #expect(try await send(client, #"{"name":"x"}"#, method: .delete) == .unprocessableContent)
        }
    }

    @Test func bodiesWithoutAJSONTypeNeverReachTheRoute() async throws {
        try await withRoutes(reaching: 0) { client throws in
            #expect(try await send(client, "id=1", type: .urlEncodedForm) == .unsupportedMediaType)
            #expect(try await send(client, #"{"id":7}"#, type: nil) == .unsupportedMediaType)
        }
    }

    @Test func structuredJSONTypesAreValidated() async throws {
        try await withRoutes(reaching: 1) { client throws in
            #expect(try await send(client, "{}", type: .jsonAPI) == .unprocessableContent)
            #expect(try await send(client, #"{"id":7}"#, type: .jsonAPI) == .ok)
        }
    }

    @Test func requestsWithoutABodyPass() async throws {
        try await withRoutes(reaching: 2) { client throws in
            #expect(try await client.get("/products").status == .ok)
            #expect(try await client.delete("/products").status == .ok)
        }
    }

    @Test func bodyLimitApplies() async throws {
        try await withRoutes(maxBodySize: 8, reaching: 0, method: .running) { client throws in
            #expect(try await send(client, #"{"id":123456789}"#) == .contentTooLarge)
        }
    }
}
