// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import Vapor

/// Returns exact JSON over HTTP without an intermediate Foundation object graph.
public struct JSONVaporResponse: AsyncResponseEncodable, Sendable {
    /// Exact value owned by this response; no model projection is performed.
    public let value: JSON
    /// Writer policy used to prepare the complete response bytes.
    public let codec: JSONVaporCodec

    /// Prepares an exact response; serialization occurs at response encoding.
    /// - Parameters:
    ///   - value: Exact JSON value to return.
    ///   - codec: Complete-buffer serialization and cancellation policy.
    public init(_ value: JSON, codec: JSONVaporCodec = .init()) {
        self.value = value
        self.codec = codec
    }

    /// Serializes completely and checks cancellation before constructing a JSON response.
    /// - Parameter request: Vapor request context; no request metadata is injected.
    /// - Returns: A complete response with JSON content type.
    /// - Throws: Writing or resource failures, or cancellation before the response exists.
    public func encodeResponse(for request: Request) async throws -> Response {
        try Task.checkCancellation()
        let bytes = try codec.serialize(value)
        try Task.checkCancellation()
        var headers = HTTPHeaders()
        headers.contentType = .json
        return Response(status: .ok, headers: headers, body: .init(data: bytes))
    }
}
