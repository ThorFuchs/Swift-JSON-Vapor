// SPDX-License-Identifier: Apache-2.0
import JSONVapor
import Vapor

struct Product: Content {
    let name: String
    let price: Double
}

@main
struct QuickStart {
    static func main() async throws {
        // Opt in before creating the application: only application/json changes.
        var content = ContentConfiguration.default()
        content.useJSONVapor()
        let app = try Application(services: .init(contentConfiguration: content))

        // Codable models, through Swift JSON
        app.post("products") { req async throws -> Product in
            try await req.content.decode(Product.self)
        }

        // Exact values, no Codable
        app.post("echo") { req async throws -> JSONVaporResponse in
            JSONVaporResponse(try await req.parseExactJSON())
        }

        try await app.run()
    }
}
