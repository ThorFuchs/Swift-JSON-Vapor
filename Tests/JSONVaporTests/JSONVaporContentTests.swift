// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import JSONVapor
import Testing
import Vapor
import VaporTesting

@Suite("JSON as Vapor content")
struct JSONVaporContentTests {
    // 2^53 + 1 and more digits than a Double or Decimal keeps.
    private static let exact = #"{"id":9007199254740993,"price":0.1000000000000000000000000000000000000000001}"#

    private func withRoutes(_ content: ContentConfiguration, _ body: (any TestClient) async throws -> Void) async throws {
        try await withApp(services: .init(contentConfiguration: content), configure: { app in
            app.get("literal") { _ -> JSON in ["ok": true, "items": [1, nil]] }
            app.post("content") { req async throws -> JSON in try await req.content.decode(JSON.self) }
            app.post("protocol") { req async throws -> JSON in try await JSON.decodeRequest(req) }
            app.post("container") { req async throws -> Response in
                var response = Response()
                try response.content.encode(try await req.content.decode(JSON.self))
                return response
            }
        }) { app in
            try await app.testing { client in try await body(client) }
        }
    }

    private func post(_ client: any TestClient, _ path: String, _ body: String, type: HTTPMediaType? = .json) async throws -> ClientResponse {
        try await client.post(URI(path: path)) {
            $0.body = .init(string: body)
            $0.headers.contentType = type
        }
    }

    private static func configuration(registered: Bool) -> ContentConfiguration {
        var content = ContentConfiguration.default()
        if registered { content.useJSONVapor() }
        return content
    }

    @Test func routesReturnLiterals() async throws {
        try await withRoutes(.default()) { client throws in
            let response = try await client.get("/literal")
            #expect(response.headers.contentType == .json)
            #expect(try await response.body.string() == #"{"ok":true,"items":[1,null]}"#)
        }
    }

    @Test(arguments: ["content", "protocol", "container"], [true, false])
    func valuesStayExact(path: String, registered: Bool) async throws {
        try await withRoutes(Self.configuration(registered: registered)) { client throws in
            let response = try await post(client, path, Self.exact)
            #expect(response.status == .ok)
            #expect(response.headers.contentType == .json)
            #expect(try await response.body.string() == Self.exact)
        }
    }

    @Test(arguments: [true, false])
    func rejectionsKeepTheirStatus(registered: Bool) async throws {
        try await withRoutes(Self.configuration(registered: registered)) { client throws in
            #expect(try await post(client, "content", #"{"id":1,"id":2}"#).status == .badRequest)
            #expect(try await post(client, "content", "{}", type: nil).status == .unsupportedMediaType)
            #expect(try await post(client, "content", "{}", type: .xml).status == .unsupportedMediaType)
        }
    }

    @Test func registeredCodecSuppliesTheLimits() async throws {
        var limits = JSONLimits.balanced
        limits[.inputBytes] = 8
        var content = ContentConfiguration.default()
        content.useJSONVapor(.init(codec: .init(parsing: .init(limits: limits), writing: .init(indentation: 2))))
        try await withRoutes(content) { client throws in
            #expect(try await post(client, "content", #"{"id":12345}"#).status == .contentTooLarge)
            #expect(try await post(client, "content", "[1]").body.string() == "[\n  1\n]")
        }
    }
}
