// SPDX-License-Identifier: Apache-2.0
import HTTPTypes
import JSON
import Vapor

/// A request body that Swift-JSON rejected, with the HTTP status Vapor should answer.
///
/// `Request.parseExactJSON(using:)` and the `application/json` content decoder throw
/// this error instead of a bare `JSONFailure`, so Vapor's `ErrorMiddleware` answers
/// a client mistake with a 4xx status, as it does for Vapor's default coder:
///
/// - `413 Content Too Large` when the body exceeds the parser's `inputBytes` limit,
/// - `500 Internal Server Error` when the configured limits themselves are invalid,
/// - `400 Bad Request` for every other rejection (syntax, invalid UTF-8,
///   duplicate keys, other parser limits, unrepresentable numbers).
///
/// The reason names only the failure code and, for streamed records, the record
/// number, never the request body.
/// Inspect ``failure`` when your host needs its own error policy.
public struct JSONVaporRequestError: AbortError, Equatable, Sendable {
    /// The Swift-JSON failure that rejected the request body.
    public let failure: JSONFailure

    /// Wraps a Swift-JSON failure raised while reading a request body.
    public init(_ failure: JSONFailure) {
        self.failure = failure
    }

    public var status: HTTPResponse.Status {
        switch failure.category {
        case .configuration:
            return .internalServerError
        case .resource where failure.resource?.metric == .inputBytes:
            return .contentTooLarge
        default:
            return .badRequest
        }
    }

    public var reason: String {
        switch failure.category {
        case .configuration:
            return "Invalid JSON limits configuration."
        case .resource:
            let metric = failure.resource.map { " (\($0.metric.rawValue))" } ?? ""
            return "JSON request body exceeds a limit\(metric)\(record)."
        default:
            return "Invalid JSON request body (\(failure.code.rawValue))\(record)."
        }
    }

    /// The one-based record number for streamed bodies; empty for a single document.
    private var record: String {
        failure.location?.record.map { " in record \($0)" } ?? ""
    }

    public var identifier: String {
        "json.\(failure.category.rawValue).\(failure.code.rawValue)"
    }
}

extension JSONVaporRequestError {
    /// Runs `body` and wraps a `JSONFailure` it throws; cancellation and other errors
    /// pass through unchanged, so a cancelled task never answers 4xx.
    static func wrapping<T>(_ body: () throws -> T) throws -> T {
        do {
            return try body()
        } catch let failure as JSONFailure where !failure.isCancellation {
            throw JSONVaporRequestError(failure)
        }
    }
}
