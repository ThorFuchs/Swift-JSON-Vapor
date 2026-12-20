// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import JSON
import JSONSchema
import JSONVapor
import Synchronization
import Testing
import Vapor
import VaporTesting

func expectFailure(_ category: JSONFailure.Category, code: JSONFailure.Code? = nil, _ work: () throws -> Void) throws {
    do { try work(); Issue.record("Expected a structured JSON failure") }
    catch let error as JSONFailure {
        #expect(error.category == category)
        if let code { #expect(error.code == code) }
    }
}

struct ContextProbe: Codable, Sendable {
    static let key = CodingUserInfoKey(rawValue: "v05.context")!
    let value: String
    init(_ value: String = "unused") { self.value = value }
    init(from decoder: any Decoder) throws {
        value = decoder.userInfo[Self.key] as? String ?? "missing"
    }
    func encode(to encoder: any Encoder) throws {
        var container = encoder.singleValueContainer()
        try container.encode(encoder.userInfo[Self.key] as? String ?? "missing")
    }
}

final class WorkProgress: Sendable {
    let completed = Mutex(0)
}
struct CancelAfterOwnedWork: Encodable, Sendable {
    let progress: WorkProgress
    func encode(to encoder: any Encoder) throws {
        var container = encoder.unkeyedContainer()
        for i in 0..<512 {
            try container.encode(i)
            progress.completed.withLock { $0 += 1 }
        }
        withUnsafeCurrentTask { $0?.cancel() }
        try container.encode(512)
    }
}

@Suite("Exact, model, schema and resource behavior")
struct JSONVaporAcceptanceTests {
    @Test("exact numeric vectors", arguments: ["9007199254740993", "0.1", "1e400", "-0", "18446744073709551616"])
    func exactNumbers(_ source: String) throws {
        let codec = JSONVaporCodec()
        let value = try codec.parse(Data(source.utf8))
        let roundtrip = try codec.parse(codec.serialize(value))
        #expect(value == roundtrip)
        if source == "-0" { #expect(value == (try codec.parse(Data("0".utf8)))) }
    }

    @Test("scalar key order and Unicode roundtrip")
    func unicodeKeys() throws {
        let codec = JSONVaporCodec()
        let value = try codec.parse(Data("{\"é\":1,\"e\u{301}\":2,\"astral\":\"🧪\"}".utf8))
        let reread = try codec.parse(codec.serialize(value))
        #expect(value == reread)
        let members = try #require(reread.objectValue).members
        #expect(members.count == 3)
        #expect(Array(members[0].key.string.utf8) == [0xc3, 0xa9])
        #expect(Array(members[1].key.string.utf8) == [0x65, 0xcc, 0x81])
    }

    @Test("escaped decoded duplicate is syntax")
    func decodedDuplicate() throws {
        try expectFailure(.syntax, code: .duplicateKey) {
            _ = try JSONVaporCodec().parse(Data(#"{"a":1,"\u0061":2}"#.utf8))
        }
    }

    @Test("strict document admission", arguments: [Data([0x22,0xff,0x22]), Data(#""\uD800""#.utf8), Data("{} {}".utf8), Data("NaN".utf8), Data("Infinity".utf8)])
    func strictAdmission(_ bytes: Data) throws {
        try expectFailure(.syntax) { _ = try JSONVaporCodec().parse(bytes) }
    }

    @Test("null and absence")
    func nullPresence() throws {
        let object = try #require(JSONVaporCodec().parse(Data(#"{"present":null}"#.utf8)).objectValue)
        #expect(object["present"] == .null)
        #expect(object["missing"] == nil)
    }

    @Test("Codable integer, binary float and key domains")
    func modelDomain() throws {
        let codec = JSONVaporCodec()
        #expect(try codec.decode(Int.self, from: Data(String(Int.max).utf8)) == Int.max)
        #expect(try codec.decode(UInt64.self, from: Data("18446744073709551615".utf8)) == UInt64.max)
        #expect(throws: DecodingError.self) { _ = try codec.decode(UInt64.self, from: Data("18446744073709551616".utf8)) }
        #expect(try codec.decode(Double.self, from: Data("9007199254740993".utf8)) == 9007199254740992)
        #expect(try codec.decode(Float.self, from: Data("16777217".utf8)) == 16777216)
        #expect(try codec.decode(Double.self, from: Data("0.1".utf8)) == 0.1)
        #expect(throws: DecodingError.self) { _ = try codec.decode(Double.self, from: Data("1e400".utf8)) }
        #expect(throws: DecodingError.self) { _ = try codec.decode([String:Int].self, from: Data("{\"é\":1,\"e\u{301}\":2}".utf8)) }
    }

    @Test("explicit Date and Data strategies")
    func datesAndData() throws {
        struct Model: Codable, Equatable { let date: Date; let bytes: Data }
        let value = Model(date: Date(timeIntervalSince1970: 0), bytes: Data([0,255]))
        for coding in [JSONCodingOptions(dateStrategy: .iso8601), .init(dateStrategy: .secondsSince1970, dataStrategy: .deferredToData)] {
            let codec = JSONVaporCodec(coding: coding)
            #expect(try codec.decode(Model.self, from: codec.encode(value)) == value)
        }
        #expect(try JSONVaporCodec().parse(JSONVaporCodec().encode(value)).objectValue?["bytes"]?.stringValue == "AP8=")
    }

    @Test("userInfo defaults, override and concurrent ownership")
    func userInfoIsolation() async throws {
        let codec = JSONVaporCodec(coding: .init(userInfo: [ContextProbe.key:"default"]))
        #expect(try codec.decode(ContextProbe.self, from: Data("null".utf8)).value == "default")
        #expect(try codec.parse(codec.encode(ContextProbe())).stringValue == "default")
        try await withThrowingTaskGroup(of: Void.self) { group in
            for i in 0..<16 {
                group.addTask { () async throws -> Void in
                    let context = "invocation-\(i)"
                    let info = [ContextProbe.key:context]
                    #expect(try codec.decode(ContextProbe.self, from: Data("null".utf8), userInfo: info).value == context)
                    #expect(try codec.parse(codec.encode(ContextProbe(), userInfo: info)).stringValue == context)
                }
            }
            try await group.waitForAll()
        }
        #expect(try codec.parse(codec.encode(ContextProbe())).stringValue == "default")
    }

    @Test("failure atomicity and public Vapor append contract")
    func encodingAtomicity() throws {
        let coder = JSONVaporContentCoder()
        var body = Data("sentinel:".utf8)
        var headers: HTTPFields = [.contentType:"text/plain", .authorization:"sentinel-header"]
        let initialHeaders = headers
        #expect(throws: (any Error).self) { try coder.encode(Double.infinity, to: &body, headers: &headers, userInfo: [:]) }
        #expect(body == Data("sentinel:".utf8)); #expect(headers == initialHeaders)
        var peerBody = body; var peerHeaders = headers
        try JSONEncoder().encode(42, to: &peerBody, headers: &peerHeaders, userInfo: [:])
        try coder.encode(42, to: &body, headers: &headers, userInfo: [:])
        #expect(body == peerBody); #expect(body == Data("sentinel:42".utf8)); #expect(headers == peerHeaders)
    }

    @Test("schema operational throws remain distinct")
    func schemaOperational() throws {
        let recursive = try JSONVaporSchema(source: ##"{"$ref":"#"}"##)
        #expect(throws: JSONSchemaEvaluationFailure(.nonproductiveReference)) { try recursive.requireValid(.null) }
        var limits = JSONLimits.balanced; limits[.stringBytes] = 4096
        let schema = try JSONVaporSchema(source: "true", options: .init(limits: limits))
        try expectFailure(.resource) { try schema.requireValid(.string(String(repeating:"x",count:4097))) }
        limits[.cancellationQuantum] = 0
        try expectFailure(.configuration) { _ = try JSONVaporSchema(source:"true", options:.init(limits:limits)) }
    }

    @Test("offline reference and required vocabulary")
    func offlineSchema() throws {
        do {
            _ = try JSONVaporSchema(source: #"{"$ref":"https://example.invalid/never-fetch"}"#)
            Issue.record("Missing offline resource was accepted")
        } catch let failure as JSONSchemaCompilationFailure { #expect(failure.category == .missingResource) }
        do {
            _ = try JSONVaporSchema(source: #"{"$id":"urn:v05:meta","$schema":"urn:v05:meta","$vocabulary":{"urn:unsupported":true}}"#)
            Issue.record("Unsupported required vocabulary was accepted")
        } catch let failure as JSONSchemaCompilationFailure { #expect(failure.category == .vocabulary) }
    }

    @Test("separate finite stage meters")
    func stageBudgets() throws {
        var limits = JSONLimits.balanced; limits[.inputBytes] = 1
        try expectFailure(.resource) { _ = try JSONVaporCodec(parsing:.init(limits:limits)).parse(Data("{}".utf8)) }
        limits = .balanced; limits[.nodes] = 0
        try expectFailure(.resource) { _ = try JSONVaporCodec(coding:.init(limits:limits)).encode(42) }
        try expectFailure(.resource) { _ = try JSONVaporCodec(coding:.init(limits:limits)).decode(Int.self,from:Data("42".utf8)) }
        try expectFailure(.resource) { _ = try JSONSchemaDocument(JSONParser().parse(#"{"type":"integer"}"#), limits:limits) }
        limits = .balanced; limits[.compileWorkUnits] = 0
        try expectFailure(.resource) { _ = try JSONVaporSchema(source:"true", options:.init(limits:limits)) }
        limits = .balanced; limits[.outputBytes] = 1
        try expectFailure(.resource) { _ = try JSONVaporCodec(writing:.init(limits:limits)).serialize(.boolean(true)) }
    }

    @Test("schema convenience uses default parse and admission")
    func schemaSourceDefaults() throws {
        let deep = #"{"annotation":"# + String(repeating:"[",count:130) + "true" + String(repeating:"]",count:130) + "}"
        try expectFailure(.resource) { _ = try JSONVaporSchema(source:deep, options:.init(limits:.offline)) }
        let raw = try JSONParser(options:.init(limits:.offline)).parse(deep)
        try expectFailure(.resource) { _ = try JSONSchemaDocument(raw) }
        let admitted = try JSONSchemaDocument(raw, limits:.offline)
        _ = try JSONVaporSchema(document:admitted, options:.init(limits:.offline))
    }

    @Test("cancellation before entry and after 512 native encodes")
    func cancellationTerminality() async throws {
        let codec = JSONVaporCodec()
        await Task {
            withUnsafeCurrentTask { $0?.cancel() }
            // Swift-JSON 2.0 reports cancellation as JSONFailure.cancelled.
            let failure = #expect(throws: JSONFailure.self) { _ = try codec.parse(Data("42".utf8)) }
            #expect(failure?.isCancellation == true)
        }.value
        let progress = WorkProgress()
        let result = try await Task {
            var body = Data("sentinel".utf8); var headers: HTTPFields = [.contentType:"text/plain"]
            let initial = headers
            do {
                try JSONVaporContentCoder().encode(CancelAfterOwnedWork(progress:progress), to:&body, headers:&headers, userInfo:[:])
                Issue.record("Cancelled encode published success")
            } catch let failure as JSONFailure where failure.isCancellation { }
            return (body == Data("sentinel".utf8), headers == initial)
        }.value
        #expect(progress.completed.withLock { $0 } == 512)
        #expect(result.0 && result.1)
        #expect(try codec.encode(42) == Data("42".utf8))
    }
}
