// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import JSONVapor
import Vapor

/// A compact runnable Vapor 5 application. No production data or credentials.
@main
struct VaporJSONExample {
    static func main() async throws {
        let codec = JSONVaporCodec()
        let schema = try JSONVaporSchema(source: #"{"type":"object","properties":{"name":{"type":"string"},"price":{"type":"number","minimum":0}},"required":["name","price"],"additionalProperties":false}"#)

        var contents = ContentConfiguration.default()
        contents.useJSONVapor(JSONVaporContentCoder(codec: codec))
        let services = Application.ServiceConfiguration(contentConfiguration: contents)
        let app = try Application(services: services)

        app.get("health") { _ -> String in "ok" }

        // Exact representation: response is never converted through Foundation JSON.
        app.get("exact") { _ async throws -> JSONVaporResponse in
            let root = try codec.parse(Data(#"{"large":9007199254740993,"precise":0.1}"#.utf8))
            return JSONVaporResponse(root, codec: codec)
        }

        app.post("echo") { request async throws -> JSONVaporResponse in
            let input = try await parseRequest(request, codec: codec)
            return JSONVaporResponse(input, codec: codec)
        }

        app.post("validated") { request async throws -> JSONVaporResponse in
            let input = try await parseRequest(request, codec: codec)
            do {
                try schema.requireValid(input)
            } catch JSONVaporSchemaError.invalid {
                throw Abort(.unprocessableContent, reason: "Content did not match the configured schema")
            }
            return JSONVaporResponse(input, codec: codec)
        }

        try await app.run()
    }

    private static func parseRequest(_ request: Request, codec: JSONVaporCodec) async throws -> JSON {
        do {
            return try await request.parseExactJSON(using: codec)
        } catch let error as JSONFailure {
            switch error.category {
            case .syntax:
                throw Abort(.badRequest, reason: "Invalid JSON document")
            case .resource:
                throw Abort(.contentTooLarge, reason: "JSON limit exceeded")
            default:
                // Do not reclassify configuration/conversion failure as client input.
                throw error
            }
        }
    }
}
