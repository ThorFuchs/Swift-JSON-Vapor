// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import Vapor

/// Streams an asynchronous sequence as JSON records, one at a time.
///
/// ```swift
/// app.get("events") { req in
///     JSONVaporStreamResponse(store.events())   // any AsyncSequence of Encodable elements
/// }
/// ```
///
/// Each record is encoded completely before its first byte is sent, and the next one is
/// requested only once the client accepted it. The writer's limits apply per record.
///
/// The status is sent before the first record. If the sequence or a record fails later,
/// the connection closes without a regular end, so the client sees a truncated answer
/// rather than a complete one. Check whatever can fail early before returning this response.
public struct JSONVaporStreamResponse<Records: AsyncSequence & Sendable>: AsyncResponseEncodable, Sendable
where Records.Element: Encodable {
    /// The elements to send, pulled once.
    public let records: Records
    /// How the response separates records.
    public let format: JSONVaporRecordFormat
    /// Writer policy and model strategies for each record.
    public let codec: JSONVaporCodec

    /// - Parameters:
    ///   - records: Elements to send; `JSON` elements stay exact.
    ///   - format: How the response separates records; also decides its content type.
    ///   - codec: Writer policy and model strategies. NDJSON ignores indentation, because a
    ///     record must stay on one line.
    public init(_ records: Records, format: JSONVaporRecordFormat = .ndjson, codec: JSONVaporCodec = .init()) {
        self.records = records
        self.format = format
        self.codec = codec
    }

    public func encodeResponse(for request: Request) async throws -> Response {
        let (records, format) = (records, format)
        var writing = codec.writer.options
        if format == .ndjson { writing.indentation = nil }
        let codec = JSONVaporCodec(parsing: codec.parser.options, writing: writing, coding: codec.codingOptions)

        let response = Response(body: .init(managedAsyncStream: { writer in
            for try await record in records {
                try Task.checkCancellation()
                var bytes = format == .textSequence ? Data([0x1E]) : Data()
                bytes.append(try codec.encode(record))
                bytes.append(0x0A)
                try await writer.writeBuffer(ByteBuffer(data: bytes))
            }
        }))
        response.headers.contentType = format.contentType
        return response
    }
}
