// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import JSONVapor
import Vapor

/// A typed model. With `useJSONVapor()` it is decoded and encoded by Swift-JSON.
struct Product: Content {
    let name: String
    let price: Double
    let tags: [String]?
}

func routes(_ app: Application, schema: JSONVaporSchema) {
    app.get("health") { _ in "ok" }

    // Exact values: no Codable, no Double. Large integers and long decimals survive.
    app.post("echo") { req async throws -> JSONVaporResponse in
        JSONVaporResponse(try await req.parseExactJSON())
    }

    // Typed content through Vapor's normal `req.content` API.
    app.post("products") { req async throws -> Product in
        try req.content.decode(Product.self)
    }

    // Exact value checked against an offline JSON Schema, compiled once at startup.
    app.post("products", "validated") { req async throws -> JSONVaporResponse in
        let value = try await req.parseExactJSON()
        try schema.requireValid(value)
        return JSONVaporResponse(value)
    }

    // The same check for a whole group: the route runs only for valid bodies.
    app.grouped(JSONVaporSchemaMiddleware(schema)).post("products", "checked") { req async throws -> JSON in
        try req.content.decode(JSON.self)
    }

    // NDJSON in, NDJSON out: one product per line, read as the client sends them.
    app.on(.POST, "products", "import", body: .stream) { req async throws -> JSON in
        var names: [JSON] = []
        for try await product in req.jsonRecords(as: Product.self) { names.append(.string(product.name)) }
        return ["imported": .array(names)]
    }
    app.get("products", "export") { _ async in
        JSONVaporStreamResponse(AsyncStream<Product> { products in
            products.yield(Product(name: "Reference Book", price: 12.5, tags: nil))
            products.yield(Product(name: "Notebook", price: 3, tags: ["paper"]))
            products.finish()
        })
    }
}
