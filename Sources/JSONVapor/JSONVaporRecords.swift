// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import JSONStreaming
import Synchronization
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
    /// app.on(.POST, "events", body: .stream) { req async throws -> String in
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
    /// Register the route with `body: .stream`; otherwise Vapor collects the body before the
    /// route runs. Only one record is held at a time, so `maxRecordSize` applies to each record.
    /// The codec's parser limits apply too: `inputBytes` to each record, `totalInputBytes`,
    /// `totalRecords` and `totalWorkUnits` to the whole body.
    ///
    /// The grammar is always strict JSON, and the request's content type is not checked.
    /// Read a body once: a streamed body cannot be replayed.
    /// - Parameters:
    ///   - type: The model of each record; `JSON` (the default) keeps records exact.
    ///   - format: How the body separates records.
    ///   - maxRecordSize: Largest record; `nil` means `app.routes.defaultMaxBodySize`.
    ///   - codec: Parser limits and model strategies.
    /// - Returns: A sequence that throws ``JSONVaporRequestError`` when Swift-JSON rejects the
    ///   body and `DecodingError` when a record does not fit the model; both answer 4xx.
    func jsonRecords<Record: Decodable>(
        as type: Record.Type = JSON.self,
        format: JSONVaporRecordFormat = .ndjson,
        maxRecordSize: ByteCount? = nil,
        using codec: JSONVaporCodec = .init()
    ) -> JSONVaporRecords<Record> {
        JSONVaporRecords(request: self, format: format, codec: codec,
                         maxRecordSize: maxRecordSize ?? application.routes.defaultMaxBodySize)
    }
}

/// The records of a streamed request body; see `Request.jsonRecords(as:format:maxRecordSize:using:)`.
public struct JSONVaporRecords<Element: Decodable>: AsyncSequence, Sendable {
    let request: Request
    let format: JSONVaporRecordFormat
    let codec: JSONVaporCodec
    let maxRecordSize: ByteCount

    public func makeAsyncIterator() -> Iterator {
        var parsing = codec.parser.options
        parsing.limits[.inputBytes] = Swift.min(parsing.limits[.inputBytes], UInt64(clamping: maxRecordSize.value))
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
///
/// Vapor's own `Request.Body` sequence stops the process for a request without a body,
/// so this reads through `drain`, which reports the end instead.
struct RequestBodyChunks: AsyncSequence, Sendable {
    let request: Request
    let chunkBytes: UInt64

    func makeAsyncIterator() -> Iterator {
        Iterator(source: RequestBodySource(request), chunkSize: Int(clamping: Swift.max(1, Swift.min(chunkBytes, 65_536))))
    }

    struct Iterator: AsyncIteratorProtocol {
        let source: RequestBodySource
        let chunkSize: Int
        private var chunks: AsyncThrowingStream<ByteBuffer, any Error>.AsyncIterator
        private var pending = ByteBuffer()

        init(source: RequestBodySource, chunkSize: Int) {
            self.source = source
            self.chunkSize = chunkSize
            self.chunks = source.chunks.makeAsyncIterator()
        }

        mutating func next() async throws -> Data? {
            try await next(isolation: nil)
        }

        mutating func next(isolation actor: isolated (any Actor)?) async throws -> Data? {
            while pending.readableBytes == 0 {
                guard let chunk = try await chunks.next(isolation: actor) else {
                    // A cancelled wait also returns nil; never report it as the end of the body.
                    try Task.checkCancellation()
                    return nil
                }
                source.acceptOldest()
                pending = chunk
            }
            return pending.readData(length: Swift.min(chunkSize, pending.readableBytes))
        }
    }
}

/// Connects Vapor's callback-based body stream to an async iterator.
///
/// Vapor sends the next chunk after the promise of the previous one succeeded. That happens
/// when the iterator takes the chunk, so at most one unread chunk waits here once reading
/// started. When the iterator goes away early, the rest is read and discarded, as Vapor does
/// with a body no route read; failing the promises would leave the connection stuck.
final class RequestBodySource: Sendable {
    private struct State {
        var open: [EventLoopPromise<Void>] = []
        var abandoned = false
    }

    let chunks: AsyncThrowingStream<ByteBuffer, any Error>
    private let state: SharedState

    /// Outlives the source, so Vapor's callback does not keep the source alive.
    private final class SharedState: Sendable {
        let value = Mutex(State())
    }

    init(_ request: Request) {
        let (chunks, continuation) = AsyncThrowingStream<ByteBuffer, any Error>.makeStream()
        let state = SharedState()
        self.chunks = chunks
        self.state = state
        let eventLoop = request.eventLoop
        request.body.drain { part in
            switch part {
            case .buffer(let buffer):
                let promise = eventLoop.makePromise(of: Void.self)
                let abandoned = state.value.withLock { state in
                    if !state.abandoned { state.open.append(promise) }
                    return state.abandoned
                }
                if abandoned { promise.succeed(()) } else { continuation.yield(buffer) }
                return promise.futureResult
            case .error(let error):
                continuation.finish(throwing: error)
            case .end:
                continuation.finish()
            }
            return eventLoop.makeSucceededVoidFuture()
        }
    }

    /// Lets Vapor continue after the oldest unread chunk.
    func acceptOldest() {
        state.value.withLock { $0.open.isEmpty ? nil : $0.open.removeFirst() }?.succeed(())
    }

    deinit {
        let open = state.value.withLock { state in
            state.abandoned = true
            defer { state.open = [] }
            return state.open
        }
        for promise in open { promise.succeed(()) }
    }
}
