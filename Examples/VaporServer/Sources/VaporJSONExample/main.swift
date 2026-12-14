// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSONVapor
import Vapor

@main
struct VaporJSONExample {
    static func main() async throws {
        let port = Int(ProcessInfo.processInfo.environment["JSONVAPOR_PORT"] ?? "8080") ?? 8080

        // Vapor 4 content coders are global: opt in before serving requests.
        // Only application/json changes.
        ContentConfiguration.global.useJSONVapor()

        let schemaSource = try String(contentsOfFile: "Content/product.schema.json", encoding: .utf8)
        let schema = try JSONVaporSchema(source: schemaSource)

        let app = try await Application.make(.development)
        app.http.server.configuration.hostname = "127.0.0.1"
        app.http.server.configuration.port = port
        routes(app, schema: schema)
        try await app.execute()
        try await app.asyncShutdown()
    }
}
