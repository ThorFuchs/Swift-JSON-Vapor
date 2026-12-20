// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import Vapor

public extension Request {
    /// Collects the request body using Vapor's own request/body limits, then
    /// parses one complete exact JSON value under the codec's independent limits.
    ///
    /// The caller must choose suitable HTTP responses for syntax, schema and
    /// quota failures. No input/error bodies are automatically logged.
    /// - Parameter codec: Exact parser policy applied after transport body collection.
    /// - Returns: One complete exact value admitted by both transport and parser policies.
    /// - Throws: ``JSONVaporRequestError`` when Swift-JSON rejects the body (an `AbortError`
    ///   with a 4xx status), Vapor's body/transport errors, or `JSONFailure.cancelled`.
    func parseExactJSON(using codec: JSONVaporCodec = .init()) async throws -> JSON {
        try Task.checkCancellation()
        let bytes = try await body.collect() ?? Data()
        try Task.checkCancellation()
        return try JSONVaporRequestError.wrapping { try codec.parse(bytes) }
    }
}
