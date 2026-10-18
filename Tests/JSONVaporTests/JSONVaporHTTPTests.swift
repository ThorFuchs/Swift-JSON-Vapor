// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import Testing
import Vapor
import VaporTesting
@testable import JSONVapor

@Suite("Vapor 5 in-memory HTTP integration")
struct JSONVaporHTTPTests {
    @Test func directExactResponseAndTypedCoder() async throws {
        let codec = JSONVaporCodec()
        var content = ContentConfiguration.default()
        content.useJSONVapor(JSONVaporContentCoder(codec: codec))
        let services = Application.ServiceConfiguration(contentConfiguration: content)

        try await withApp(services: services, configure: { app in
            app.get("exact") { _ async throws -> JSONVaporResponse in
                let doc = try codec.parse(Data(#"{"n":9007199254740993,"message":"ready"}"#.utf8))
                return JSONVaporResponse(doc, codec: codec)
            }
            app.post("echo") { req async throws -> JSONVaporResponse in
                JSONVaporResponse(try await req.parseExactJSON(using: codec), codec: codec)
            }
        }) { app in
            try await app.testing { client in
                let response = try await client.get("/exact")
                #expect(response.status == .ok)
                #expect(response.headers.contentType == .json)
                let text = try await response.body.requireString()
                let bytes = Data(text.utf8)
                let decoded = try codec.parse(bytes)
                #expect(try decoded.objectValue?["n"]?.numberValue?.numericText() == "9007199254740993")
            }
        }
    }
}
