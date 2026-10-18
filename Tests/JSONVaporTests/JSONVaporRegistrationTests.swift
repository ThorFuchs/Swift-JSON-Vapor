// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import JSON
import JSONVapor
import Testing
import Vapor
import VaporTesting

private struct MarkerCoder: ContentEncoder, ContentDecoder {
    let marker: String
    func encode(_ value: some Encodable, to body: inout Data, headers: inout HTTPFields, userInfo: [CodingUserInfoKey:any Sendable]) throws {
        body.append(Data(marker.utf8))
    }
    func decode<D:Decodable>(_ type: D.Type, from body: Data, headers: HTTPFields, userInfo: [CodingUserInfoKey:any Sendable]) throws -> D {
        try JSONDecoder().decode(type, from:Data("\"\(marker)\"".utf8))
    }
}

@Suite("V0.5 opt-in registration")
struct JSONVaporRegistrationTests {
    @Test("V05-17/29 protocol userInfo and unrelated/app registration isolation")
    func registrationAndContext() async throws {
        var config = ContentConfiguration.default()
        config.use(encoder:MarkerCoder(marker:"jsonapi"),for:.jsonAPI)
        config.use(decoder:MarkerCoder(marker:"jsonapi"),for:.jsonAPI)
        config.use(encoder:MarkerCoder(marker:"plain"),for:.plainText)
        config.use(decoder:MarkerCoder(marker:"plain"),for:.plainText)
        let codec = JSONVaporCodec(coding:.init(userInfo:[ContextProbe.key:"default"]))
        config.useJSONVapor(.init(codec:codec))
        for (type,expected) in [(HTTPMediaType.jsonAPI,"jsonapi"),(.plainText,"plain")] {
            var body = Data(); var headers = HTTPFields()
            try config.requireEncoder(for:type).encode(42,to:&body,headers:&headers,userInfo:[:])
            #expect(body == Data(expected.utf8))
            #expect(try config.requireDecoder(for:type).decode(String.self,from:Data(),headers:headers,userInfo:[:]) == expected)
        }
        var body = Data(); var headers = HTTPFields()
        let info = [ContextProbe.key:"per-call"]
        try config.requireEncoder(for:.json).encode(ContextProbe(),to:&body,headers:&headers,userInfo:info)
        #expect(try codec.parse(body).stringValue == "per-call")
        #expect(try config.requireDecoder(for:.json).decode(ContextProbe.self,from:body,headers:headers,userInfo:info).value == "per-call")
        try await withApp(services:.init(contentConfiguration:config)) { configured in
            let configuredEncoder = try configured.client.contentConfiguration.requireEncoder(for:.json)
            #expect(configuredEncoder is JSONVaporContentCoder)
            try await withApp { independent in
                let encoder = try independent.client.contentConfiguration.requireEncoder(for:.json)
                let decoder = try independent.client.contentConfiguration.requireDecoder(for:.json)
                #expect(encoder is JSONEncoder)
                #expect(decoder is JSONDecoder)
            }
        }
    }
}
