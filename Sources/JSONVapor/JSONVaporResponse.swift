// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import Vapor

/// Returns exact JSON over HTTP without an intermediate Foundation object graph.
public struct JSONVaporResponse: ResponseEncodable, Sendable {
    public let value: JSON
    public let codec: JSONVaporCodec

    public init(_ value: JSON, codec: JSONVaporCodec = .init()) {
        self.value = value
        self.codec = codec
    }

    public func encodeResponse(for request: Request) async throws -> Response {
        try Task.checkCancellation()
        let bytes = try codec.serialize(value)
        try Task.checkCancellation()
        var response = Response(body: .init(data: bytes))
        response.headers.contentType = .json
        return response
    }
}
