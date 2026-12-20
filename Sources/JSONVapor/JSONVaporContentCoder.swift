// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import JSON
import Vapor

/// Opt-in Vapor 5 JSON codec, interchangeable through ContentConfiguration.
///
/// Vapor callers request Codable model conversion. For exact untyped JSON,
/// prefer Request.parseExactJSON and JSONVaporResponse: neither passes through
/// arbitrary Swift value representations.
public struct JSONVaporContentCoder: ContentEncoder, ContentDecoder, Sendable {
    /// Immutable exact codec and model strategies reused with independent call state.
    public let codec: JSONVaporCodec

    /// Creates an opt-in content coder with explicit codec policies.
    /// - Parameter codec: Parsing, writing and typed conversion configuration.
    public init(codec: JSONVaporCodec = .init()) {
        self.codec = codec
    }

    /// Completes typed serialization before appending and setting the JSON content type.
    /// - Parameters:
    ///   - encodable: The model to encode through the native JSON value encoder.
    ///   - body: Existing response bytes to append to only after successful serialization.
    ///   - headers: Response headers whose content type changes only on success.
    ///   - userInfo: Per-call metadata overriding configured defaults.
    /// - Throws: Model/callback, resource, writing or cancellation failures; body/headers remain unchanged on failure.
    public func encode(
        _ encodable: some Encodable,
        to body: inout Data,
        headers: inout HTTPFields,
        userInfo: [CodingUserInfoKey: any Sendable]
    ) throws {
        // Avoid partially mutating a caller's body or headers on failure.
        let serialized = try codec.encode(encodable, userInfo: userInfo)
        try Task.checkCancellation()
        body.append(serialized)
        headers.contentType = .json
    }

    /// Admits the complete body and projects it to the requested Swift model.
    /// - Parameters:
    ///   - decodable: Requested type defining the model's representable domain.
    ///   - body: Complete request JSON bytes.
    ///   - headers: Vapor-supplied headers; these do not select coding strategies.
    ///   - userInfo: Per-call metadata overriding configured defaults.
    /// - Returns: The requested model under the codec's explicit strategies.
    /// - Throws: ``JSONVaporRequestError`` when Swift-JSON rejects the body, `DecodingError`
    ///   when it does not fit `Model` (both answer 4xx), or `JSONFailure.cancelled`.
    public func decode<Model: Decodable>(
        _ decodable: Model.Type,
        from body: Data,
        headers: HTTPFields,
        userInfo: [CodingUserInfoKey: any Sendable]
    ) throws -> Model {
        try JSONVaporRequestError.wrapping { try codec.decode(decodable, from: body, userInfo: userInfo) }
    }
}

public extension ContentConfiguration {
    /// Opt-in replacement only for application/json. JSON:API stays unchanged.
    /// Configure before Application initialization in Vapor 5.
    /// - Parameter coder: The immutable encoder/decoder pair to register for JSON.
    mutating func useJSONVapor(_ coder: JSONVaporContentCoder = .init()) {
        use(encoder: coder, for: .json)
        use(decoder: coder, for: .json)
    }
}
