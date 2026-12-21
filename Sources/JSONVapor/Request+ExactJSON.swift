// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import Vapor

public extension Request {
    /// Collects the request body using Vapor's own body limit, then parses
    /// one complete exact JSON value under the codec's independent limits.
    ///
    /// No input or error bodies are logged.
    /// - Parameter codec: Exact parser policy applied after body collection.
    /// - Returns: One complete exact value admitted by both transport and parser limits.
    /// - Throws: ``JSONVaporRequestError`` when Swift-JSON rejects the body (an `AbortError`
    ///   with a 4xx status), Vapor's body errors, or `JSONFailure.cancelled`.
    func parseExactJSON(using codec: JSONVaporCodec = .init()) async throws -> JSON {
        try Task.checkCancellation()
        let buffer = try await body.collect(max: application.routes.defaultMaxBodySize.value).get()
        try Task.checkCancellation()
        let bytes = buffer.map { Data($0.readableBytesView) } ?? Data()
        return try JSONVaporRequestError.wrapping { try codec.parse(bytes) }
    }
}
