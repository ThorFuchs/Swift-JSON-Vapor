// SPDX-License-Identifier: Apache-2.0
import Foundation
import Vapor

// Vapor 4 content coders work on ByteBuffer. These helpers let the unit tests
// compare bodies as Data, as they do on the Vapor 5 line.
extension ContentEncoder {
    func encode(_ value: some Encodable, to body: inout Data, headers: inout HTTPHeaders,
                userInfo: [CodingUserInfoKey: any Sendable]) throws {
        var buffer = ByteBufferAllocator().buffer(bytes: body)
        try encode(value, to: &buffer, headers: &headers, userInfo: userInfo)
        body = Data(buffer.readableBytesView)
    }
}

extension ContentDecoder {
    func decode<D: Decodable>(_ type: D.Type, from body: Data, headers: HTTPHeaders,
                              userInfo: [CodingUserInfoKey: any Sendable]) throws -> D {
        try decode(type, from: ByteBufferAllocator().buffer(bytes: body), headers: headers, userInfo: userInfo)
    }
}
