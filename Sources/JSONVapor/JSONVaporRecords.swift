// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import JSONStreaming
import Vapor

/// How a streamed body separates its JSON records.
public enum JSONVaporRecordFormat: Sendable, Equatable {
    /// One JSON value per line (`application/x-ndjson`), also known as JSON Lines.
    case ndjson
    /// RFC 7464 JSON text sequences (`application/json-seq`).
    case textSequence

    /// The content type of a response in this format.
    public var contentType: HTTPMediaType {
        switch self {
        case .ndjson: HTTPMediaType(type: "application", subType: "x-ndjson")
        case .textSequence: HTTPMediaType(type: "application", subType: "json-seq")
        }
    }
}

public extension Request {
    /// Reads the request body record by record, without collecting it first.
    ///
    /// ```swift
    /// app.post("events") { req async throws -> String in
    ///     var count = 0
    ///     for try await event in req.jsonRecords(as: Event.self) {
    ///         try await store(event)
    ///         count += 1
    ///     }
    ///     return "\(count) events stored"
    /// }
    /// ```
    ///
    /// The server reads on only when the route asks for the next record, so a slow route
    /// slows the client down instead of filling memory. Records before a malformed one
    /// have already been delivered when the error is thrown.
    ///
    /// Only one record is held at a time, so Vapor's body limit (`Request.maxBodySize`, set per
    /// route with `on(_:_:maxBodySize:)`) applies to each record instead of the whole body.
    /// The codec's parser limits apply too: `inputBytes` to each record, `totalInputBytes`,
    /// `totalRecords` and `totalWorkUnits` to the whole body.
    ///
    /// The grammar is always strict JSON, and the request's content type is not checked.
    /// Read a body once: a streamed body cannot be replayed.
    /// - Parameters:
    ///   - type: The model of each record; `JSON` (the default) keeps records exact.
    ///   - format: How the body separates records.
    ///   - codec: Parser limits and model strategies.
    /// - Returns: A sequence that throws ``JSONVaporRequestError`` when Swift-JSON rejects the
    ///   body and `DecodingError` when a record does not fit the model; both answer 4xx.
    func jsonRecords<Record: Decodable>(
        as type: Record.Type = JSON.self,
        format: JSONVaporRecordFormat = .ndjson,
        using codec: JSONVaporCodec = .init()
    ) -> JSONVaporRecords<Record> {
        JSONVaporRecords(request: self, format: format, codec: codec)
    }
}

/// The records of a streamed request body; see `Request.jsonRecords(as:format:using:)`.
public struct JSONVaporRecords<Element: Decodable>: AsyncSequence, Sendable {
    let request: Request
    let format: JSONVaporRecordFormat
    let codec: JSONVaporCodec

    public func makeAsyncIterator() -> Iterator {
        var parsing = codec.parser.options
        parsing.limits[.inputBytes] = Swift.min(parsing.limits[.inputBytes], UInt64(clamping: request.maxBodySize.value))
        let chunks = RequestBodyChunks(request: request, chunkBytes: parsing.limits[.chunkBytes])
        switch format {
        case .ndjson:
            let options = NDJSONOptions(limits: parsing.limits, interoperability: parsing.interoperability)
            return Iterator(values: .ndjson(NDJSONValueSequence(chunks, options: options).makeAsyncIterator()), codec: codec)
        case .textSequence:
            var options = JSONTextSequenceOptions(limits: parsing.limits)
            options.interoperability = parsing.interoperability
            return Iterator(values: .textSequence(JSONTextSequence(chunks, options: options).makeAsyncIterator()), codec: codec)
        }
    }

    /// Reads one record per call; never call `next()` concurrently.
    public struct Iterator: AsyncIteratorProtocol {
        fileprivate enum Values {
            case ndjson(NDJSONValueSequence<RequestBodyChunks>.Iterator)
            case textSequence(JSONTextSequence<RequestBodyChunks>.Iterator)
            case finished
        }

        fileprivate var values: Values
        fileprivate let codec: JSONVaporCodec

        public mutating func next() async throws -> Element? {
            try await next(isolation: nil)
        }

        public mutating func next(isolation actor: isolated (any Actor)?) async throws -> Element? {
            // Stays finished if anything below throws.
            let current = values
            values = .finished
            do {
                let value: JSON?
                let rest: Values
                switch current {
                case .ndjson(var iterator):
                    value = try await iterator.next(isolation: actor)
                    rest = .ndjson(iterator)
                case .textSequence(var iterator):
                    value = try await iterator.next(isolation: actor)
                    rest = .textSequence(iterator)
                case .finished:
                    return nil
                }
                guard let value else { return nil }
                let record = try codec.decode(Element.self, from: value)
                values = rest
                return record
            } catch let failure as JSONFailure where !failure.isCancellation {
                throw JSONVaporRequestError(failure)
            }
        }
    }
}

extension JSONVaporCodec {
    /// Projects a parsed value onto a model with the configured strategies.
    func decode<Model: Decodable>(_ type: Model.Type, from value: JSON) throws -> Model {
        if let exact = value as? Model, Model.self == JSON.self { return exact }
        return try JSONValueDecoder(options: codingOptions).decode(type, from: value)
    }
}

/// Pulls a request body chunk by chunk, each no larger than the parser accepts.
struct RequestBodyChunks: AsyncSequence, Sendable {
    let request: Request
    let chunkBytes: UInt64

    func makeAsyncIterator() -> Iterator {
        Iterator(request: request, chunkSize: Int(clamping: Swift.max(1, Swift.min(chunkBytes, 65_536))))
    }

    struct Iterator: AsyncIteratorProtocol {
        let request: Request
        let chunkSize: Int
        private var pending = Data()
        private var started = false
        private var ended = false

        init(request: Request, chunkSize: Int) {
            self.request = request
            self.chunkSize = chunkSize
        }

        mutating func next() async throws -> Data? {
            try await next(isolation: nil)
        }

        mutating func next(isolation actor: isolated (any Actor)?) async throws -> Data? {
            if !started {
                started = true
                // Vapor replays a collected body to every reader, so take it only once.
                if let collected = request.body.data {
                    pending = collected
                    ended = true
                }
            }
            while pending.isEmpty {
                if ended { return nil }
                (pending, ended) = try await Self.read(request)
            }
            let chunk = pending.prefix(chunkSize)
            pending = pending.dropFirst(chunkSize)
            return chunk
        }

        /// Copies the next part of a live body and reports whether the body ended with it.
        private static func read(_ request: Request) async throws -> (Data, Bool) {
            try await request.body.withReader { reader in
                try await reader.read { bytes, isEnd in
                    (bytes.withUnsafeBufferPointer { unsafe Data($0) }, isEnd)
                }
            }
        }
    }
}
