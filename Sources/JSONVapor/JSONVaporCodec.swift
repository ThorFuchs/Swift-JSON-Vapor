// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON

/// Exact JSON parsing and writing plus explicitly typed native Codable conversion.
///
/// This is an immutable, invocation-owned bridge, not a new JSON parser.
/// Parsing/writing use Swift-JSON's published strict codec and finite limits.
/// `Decodable` models can narrow the value domain: see the fidelity contract.
public struct JSONVaporCodec: Sendable {
    public let parser: JSONParser
    public let writer: JSONWriter
    public let codingOptions: JSONCodingOptions

    /// Defaults to Swift-JSON resource profiles and explicit ISO-8601 date coding.
    /// Foundation JSONEncoder's ISO-8601 output is not promised to be byte-identical.
    public init(
        parsing: JSONParsingOptions = .init(),
        writing: JSONWritingOptions = .init(),
        coding: JSONCodingOptions = .init(dateStrategy: .iso8601)
    ) {
        self.parser = JSONParser(options: parsing)
        self.writer = JSONWriter(options: writing)
        self.codingOptions = coding
    }

    /// Exact, complete JSON document parsing; no Codable model conversion.
    public func parse(_ bytes: Data) throws -> JSON {
        try parser.parse(bytes)
    }

    /// Exact output from a JSON value. Default number spelling is normalized.
    public func serialize(_ value: JSON) throws -> Data {
        try writer.write(value)
    }

    /// Typed decode goes through the exact JSON tree; the requested Swift type
    /// determines whether numeric or key-domain projection is representable.
    public func decode<Model: Decodable>(
        _ type: Model.Type,
        from bytes: Data,
        userInfo: [CodingUserInfoKey: any Sendable] = [:]
    ) throws -> Model {
        let root = try parse(bytes)
        return try JSONValueDecoder(options: codingOptions(merging: userInfo)).decode(type, from: root)
    }

    /// Typed encode uses the native JSON value encoder, then the exact writer.
    public func encode<Model: Encodable>(
        _ model: Model,
        userInfo: [CodingUserInfoKey: any Sendable] = [:]
    ) throws -> Data {
        let value = try JSONValueEncoder(options: codingOptions(merging: userInfo)).encode(model)
        return try serialize(value)
    }

    private func codingOptions(merging requestInfo: [CodingUserInfoKey: any Sendable]) -> JSONCodingOptions {
        var adjusted = codingOptions
        adjusted.userInfo.merge(requestInfo) { _, incoming in incoming }
        return adjusted
    }
}
