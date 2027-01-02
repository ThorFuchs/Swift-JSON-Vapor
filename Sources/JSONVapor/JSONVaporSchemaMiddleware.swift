// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import Vapor

/// Checks JSON request bodies against a schema before the route runs.
///
/// ```swift
/// let products = app.grouped(JSONVaporSchemaMiddleware(schema))
/// products.post("products") { req in try req.content.decode(Product.self) }
/// ```
///
/// The route only runs for a body that completed validation with a valid verdict:
///
/// - `422 Unprocessable Entity` for a body that does not match the schema,
/// - `400` or `413` for a body that Swift-JSON rejects, see ``JSONVaporRequestError``,
/// - `415 Unsupported Media Type` for a body whose content type is missing or not JSON
///   (`application/json` or a `+json` type), so no body reaches the route unchecked.
///
/// A request without a body passes, so one group can hold `GET` routes too. `POST`, `PUT`
/// and `PATCH` always need a body.
///
/// The middleware collects the body under Vapor's body limit and the route reads the same
/// bytes again; do not use it in front of a route that streams its body. The route parses
/// the body a second time. Where that matters, call ``JSONVaporSchema/requireValid(_:)``
/// in the route instead.
public struct JSONVaporSchemaMiddleware: AsyncMiddleware {
    /// The compiled schema every request body must match.
    public let schema: JSONVaporSchema
    /// Parser policy for the validated value.
    public let codec: JSONVaporCodec
    /// How much of the body to collect; `nil` means `app.routes.defaultMaxBodySize`.
    public let maxBodySize: ByteCount?

    /// - Parameters:
    ///   - schema: A schema compiled once at startup.
    ///   - codec: Parser policy; use the one your routes use, so both accept the same bodies.
    ///   - maxBodySize: Body limit. A limit set on a single route applies after middleware
    ///     ran, so a group whose routes accept larger bodies needs it here.
    public init(_ schema: JSONVaporSchema, codec: JSONVaporCodec = .init(), maxBodySize: ByteCount? = nil) {
        self.schema = schema
        self.codec = codec
        self.maxBodySize = maxBodySize
    }

    public func respond(to request: Request, chainingTo next: any AsyncResponder) async throws -> Response {
        let limit = maxBodySize ?? request.application.routes.defaultMaxBodySize
        let body = try await request.body.collect(max: limit.value).get()
        // Vapor hands over a small body already collected, without checking the limit.
        guard body.map({ $0.readableBytes <= limit.value }) ?? true else { throw Abort(.payloadTooLarge) }
        let bytes = body.map { Data($0.readableBytesView) } ?? Data()
        if bytes.isEmpty, ![.POST, .PUT, .PATCH].contains(request.method) {
            return try await next.respond(to: request)
        }
        guard bytes.isEmpty || request.headers.contentType?.isJSON == true else {
            throw Abort(.unsupportedMediaType)
        }
        try Task.checkCancellation()
        try schema.requireValid(JSONVaporRequestError.wrapping { try codec.parse(bytes) })
        return try await next.respond(to: request)
    }
}

private extension HTTPMediaType {
    /// `application/json` or a structured `+json` type (RFC 6839).
    var isJSON: Bool {
        self == .json || subType.lowercased().hasSuffix("+json")
    }
}
