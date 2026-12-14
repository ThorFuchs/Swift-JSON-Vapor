// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSONVapor
import Vapor

@main
struct VaporJSONExample {
    static func main() async throws {
        let port = Int(ProcessInfo.processInfo.environment["JSONVAPOR_PORT"] ?? "8080") ?? 8080

        // Opt in before creating the application: only application/json changes.
        var content = ContentConfiguration.default()
        content.useJSONVapor()

        let schemaSource = try String(contentsOfFile: "Content/product.schema.json", encoding: .utf8)
        let schema = try JSONVaporSchema(source: schemaSource)

        let app = try Application(
            configuration: .init(address: .hostname("127.0.0.1", port: port)),
            services: .init(contentConfiguration: content)
        )
        routes(app, schema: schema)
        try await app.run()
    }
}
