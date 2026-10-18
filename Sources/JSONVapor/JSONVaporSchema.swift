// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import JSONSchema

/// A compiled, immutable, offline Draft 2020-12 schema plan.
///
/// Compile once at application startup; validation of each JSON value owns
/// independent evaluation state and finite quota accounting.
public struct JSONVaporSchema: Sendable {
    public let plan: CompiledJSONSchema
    public let options: JSONSchemaOptions

    public init(document: JSONSchemaDocument, options: JSONSchemaOptions = .init()) throws {
        self.plan = try JSONSchemaCompiler(options: options).compile(document)
        self.options = options
    }

    /// Parses and admits the source under the engine's default balanced profiles.
    /// `options` controls compilation and evaluation, each with its own meter.
    /// For explicit admission limits, prepare a JSONSchemaDocument separately.
    public init(source: String, options: JSONSchemaOptions = .init()) throws {
        let raw = try JSONParser().parse(source)
        try self.init(document: JSONSchemaDocument(raw), options: options)
    }

    /// An ordinary false verdict is not an operational exception.
    public func validate(_ value: JSON) throws -> JSONValidationResult {
        try plan.validate(value, options: options)
    }

    /// The error intentionally exposes no raw input or schema detail to an HTTP client.
    public func requireValid(_ value: JSON) throws {
        guard try validate(value).isValid else { throw JSONVaporSchemaError.invalid }
    }
}

public enum JSONVaporSchemaError: Error, Sendable, Equatable {
    case invalid
}
