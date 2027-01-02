// SPDX-License-Identifier: Apache-2.0
import JSON
import Vapor

/// Exact JSON values as Vapor content.
///
/// Routes can return `JSON` and decode it with `request.content.decode(JSON.self)`.
/// `application/json` bodies always go through Swift-JSON, also when the application
/// did not call `useJSONVapor()`, so no digit passes through Foundation's coders.
/// The codec registered with `useJSONVapor(_:)` supplies the limits; without one
/// the default ``JSONVaporCodec`` does.
///
/// This holds for `JSON` itself. A model with a `JSON` property, or `[JSON]`, uses
/// the registered coder: call `useJSONVapor()` to keep those exact.
extension JSON: @retroactive RequestDecodable, @retroactive ResponseEncodable,
    @retroactive AsyncRequestDecodable, @retroactive AsyncResponseEncodable, @retroactive Content {
    /// Decodes the collected request body as one exact value.
    public static func decodeRequest(_ request: Request) async throws -> JSON {
        try request.content.decode(JSON.self)
    }

    /// Decodes the collected request body as one exact value.
    public static func decodeRequest(_ request: Request) -> EventLoopFuture<JSON> {
        request.eventLoop.makeCompletedFuture { try request.content.decode(JSON.self) }
    }

    /// Answers with the exact value as `application/json`.
    public func encodeResponse(for request: Request) async throws -> Response {
        try response()
    }

    /// Answers with the exact value as `application/json`.
    public func encodeResponse(for request: Request) -> EventLoopFuture<Response> {
        request.eventLoop.makeCompletedFuture { try response() }
    }

    private func response() throws -> Response {
        let response = Response()
        try response.content.encode(self)
        return response
    }
}

public extension ContentContainer {
    /// Decodes one exact value; `application/json` never passes through a Foundation coder.
    /// - Throws: ``JSONVaporRequestError`` when Swift-JSON rejects the body, or Vapor's own
    ///   errors, such as `415 Unsupported Media Type` without a content type.
    func decode(_: JSON.Type) throws -> JSON {
        guard contentType == .json else {
            // Other media types keep the application's coder, or Vapor's 415.
            return try decodeWithRegisteredCoder()
        }
        return try decode(JSON.self, using: ContentConfiguration.global.jsonVaporDecoder)
    }

    /// Encodes one exact value as `application/json`, never through a Foundation coder.
    mutating func encode(_ content: JSON) throws {
        try encode(content, using: ContentConfiguration.global.jsonVaporEncoder)
    }

    /// Reaches Vapor's generic overload, which the one for `JSON` would otherwise shadow.
    private func decodeWithRegisteredCoder<Value: Content>(_: Value.Type = JSON.self) throws -> Value {
        try decode(Value.self)
    }
}

extension ContentConfiguration {
    /// The registered Swift-JSON decoder for `application/json`, or the default one.
    var jsonVaporDecoder: JSONVaporContentCoder {
        (try? requireDecoder(for: .json)) as? JSONVaporContentCoder ?? .init()
    }

    /// The registered Swift-JSON encoder for `application/json`, or the default one.
    var jsonVaporEncoder: JSONVaporContentCoder {
        (try? requireEncoder(for: .json)) as? JSONVaporContentCoder ?? .init()
    }
}
