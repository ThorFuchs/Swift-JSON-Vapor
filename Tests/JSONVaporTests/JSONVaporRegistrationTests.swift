// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import JSONVapor
import Testing
import Vapor
import VaporTesting

private struct MarkerCoder: ContentEncoder, ContentDecoder {
    let marker: String
    func encode<E: Encodable>(_ value: E, to body: inout ByteBuffer, headers: inout HTTPHeaders) throws {
        body.writeString(marker)
    }
    func decode<D: Decodable>(_ type: D.Type, from body: ByteBuffer, headers: HTTPHeaders) throws -> D {
        try JSONDecoder().decode(type, from: Data("\"\(marker)\"".utf8))
    }
}

@Suite("Opt-in registration")
struct JSONVaporRegistrationTests {
    @Test("protocol userInfo and unrelated/app registration isolation")
    func registrationAndContext() throws {
        var config = ContentConfiguration.default()
        config.use(encoder:MarkerCoder(marker:"jsonapi"),for:.jsonAPI)
        config.use(decoder:MarkerCoder(marker:"jsonapi"),for:.jsonAPI)
        config.use(encoder:MarkerCoder(marker:"plain"),for:.plainText)
        config.use(decoder:MarkerCoder(marker:"plain"),for:.plainText)
        let codec = JSONVaporCodec(coding:.init(userInfo:[ContextProbe.key:"default"]))
        config.useJSONVapor(.init(codec:codec))
        for (type,expected) in [(HTTPMediaType.jsonAPI,"jsonapi"),(.plainText,"plain")] {
            var body = Data(); var headers = HTTPHeaders()
            try config.requireEncoder(for:type).encode(42,to:&body,headers:&headers,userInfo:[:])
            #expect(body == Data(expected.utf8))
            #expect(try config.requireDecoder(for:type).decode(String.self,from:Data(),headers:headers,userInfo:[:]) == expected)
        }
        var body = Data(); var headers = HTTPHeaders()
        let info = [ContextProbe.key:"per-call"]
        try config.requireEncoder(for:.json).encode(ContextProbe(),to:&body,headers:&headers,userInfo:info)
        #expect(try codec.parse(body).stringValue == "per-call")
        #expect(try config.requireDecoder(for:.json).decode(ContextProbe.self,from:body,headers:headers,userInfo:info).value == "per-call")
        // Registration changes only the configuration it is applied to.
        let untouched = ContentConfiguration.default()
        #expect(try untouched.requireEncoder(for:.json) is JSONEncoder)
        #expect(try untouched.requireDecoder(for:.json) is JSONDecoder)
    }
}
