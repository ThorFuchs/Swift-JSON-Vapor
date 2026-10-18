// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import JSON
import Testing
import Vapor
@testable import JSONVapor

@Suite("Exact JSON and native model paths")
struct JSONVaporCodecTests {
    private struct User: Codable, Equatable, Sendable {
        let name: String
        let visits: Int
    }

    @Test func parsesAndWritesLargeIntegerWithoutDoubleProjection() throws {
        let codec = JSONVaporCodec()
        let raw = Data(#"{"n":9007199254740993,"label":"ok"}"#.utf8)
        let value = try codec.parse(raw)
        let numericText = try value.objectValue?["n"]?.numberValue?.numericText()
        let text = try #require(numericText)
        #expect(text == "9007199254740993")
        let reread = try codec.parse(codec.serialize(value))
        #expect(value == reread)
    }

    @Test func composedAndDecomposedKeysRemainDistinct() throws {
        let raw = Data("{\"é\":1,\"e\u{301}\":2}".utf8)
        let value = try JSONVaporCodec().parse(raw)
        let object = try #require(value.objectValue)
        #expect(object.members.count == 2)
        #expect(try object["é"]?.numberValue?.numericText() == "1")
        #expect(try object["e\u{301}"]?.numberValue?.numericText() == "2")
    }

    @Test func rejectsDuplicatedDecodedExactKeys() throws {
        #expect(throws: (any Error).self) {
            _ = try JSONVaporCodec().parse(Data(#"{"a":1,"a":2}"#.utf8))
        }
    }

    @Test func typedModelRoundTrip() throws {
        let codec = JSONVaporCodec()
        let user = User(name: "Ada", visits: 17)
        #expect(try codec.decode(User.self, from: codec.encode(user)) == user)
    }

    @Test func rejectedOutputDoesNotAppendToExistingBody() throws {
        let coder = JSONVaporContentCoder()
        var body = Data("untouched".utf8)
        var headers = HTTPFields()
        // Nonfinite values are not valid JSON numbers.
        #expect(throws: (any Error).self) {
            try coder.encode(Double.infinity, to: &body, headers: &headers, userInfo: [:])
        }
        #expect(body == Data("untouched".utf8))
    }

    @Test func independentlyDecodesModelsThroughVaporCoder() throws {
        let coder = JSONVaporContentCoder()
        var headers = HTTPFields()
        var bytes = Data()
        try coder.encode(User(name: "Grace", visits: 3), to: &bytes, headers: &headers, userInfo: [:])
        #expect(try coder.decode(User.self, from: bytes, headers: headers, userInfo: [:]) == User(name: "Grace", visits: 3))
    }
}
