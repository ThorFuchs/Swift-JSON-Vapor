// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import Vapor

/// Returns exact JSON over HTTP without an intermediate Foundation object graph.
public struct JSONVaporResponse: ResponseEncodable, Sendable {
    /// Exact value owned by this response; no model projection is performed.
    public let value: JSON
    /// Writer policy used to prepare the complete response bytes.
    public let codec: JSONVaporCodec

    /// Prepares an exact response facade; serialization occurs at response encoding.
    /// - Parameters:
    ///   - value: Exact JSON value to return.
    ///   - codec: Complete-buffer serialization and cancellation policy.
    public init(_ value: JSON, codec: JSONVaporCodec = .init()) {
        self.value = value
        self.codec = codec
    }

    /// Serializes completely and checks cancellation before constructing a JSON response.
    /// - Parameter request: Vapor protocol context; no request metadata is implicitly injected.
    /// - Returns: A complete response with JSON content type and exact value semantics.
    /// - Throws: Writing/resource failures or cancellation before successful publication.
    public func encodeResponse(for request: Request) async throws -> Response {
        try Task.checkCancellation()
        let bytes = try codec.serialize(value)
        try Task.checkCancellation()
        var response = Response(body: .init(data: bytes))
        response.headers.contentType = .json
        return response
    }
}
