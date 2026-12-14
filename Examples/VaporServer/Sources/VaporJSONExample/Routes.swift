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
        try await req.content.decode(Product.self)
    }

    // Exact value checked against an offline JSON Schema, compiled once at startup.
    app.post("products", "validated") { req async throws -> JSONVaporResponse in
        let value = try await req.parseExactJSON()
        try schema.requireValid(value)
        return JSONVaporResponse(value)
    }
}
