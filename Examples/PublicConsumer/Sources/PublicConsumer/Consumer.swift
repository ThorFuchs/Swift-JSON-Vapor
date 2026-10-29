// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import JSONVapor
import Vapor

@main
struct PublicConsumer {
    static func main() async throws {
        let codec = JSONVaporCodec()
        let value = try codec.parse(Data(#"{"n":9007199254740993,"fraction":0.1}"#.utf8))
        let roundtrip = try codec.parse(codec.serialize(value))
        guard value == roundtrip else { throw ConsumerFailure.exactness }
        let schema = try JSONVaporSchema(source:#"{"type":"object","required":["n"]}"#)
        try schema.requireValid(value)
        var configuration = ContentConfiguration.default()
        configuration.useJSONVapor(.init(codec:codec))
        var body = Data(); var headers = Response().headers
        try configuration.requireEncoder(for:.json).encode(42,to:&body,headers:&headers,userInfo:[:])
        let integer = try configuration.requireDecoder(for:.json).decode(Int.self,from:body,headers:headers,userInfo:[:])
        guard integer == 42 else { throw ConsumerFailure.model }
        var response = try await JSONVaporResponse(value).encodeResponse(for:Request(contentConfiguration:configuration))
        let bytes = try await response.body.collect()
        guard response.status == .ok, response.headers.contentType == .json,
              let bytes, try codec.parse(bytes) == value else { throw ConsumerFailure.response }
        print("PUBLIC CONSUMER PASS: exact codec, native Codable, registration, schema, public Request/Response")
        try await DocumentationExamples.run()
        print("PUBLIC DOCUMENTATION PASS: all extracted executable README/DocC examples and lifecycle cleanup")
    }
    enum ConsumerFailure: Error { case exactness, model, response }
}
