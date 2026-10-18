// SPDX-License-Identifier: Apache-2.0
import Foundation
import CoreFoundation
import JSON
import YYJSON

public enum Peer: String, CaseIterable, Codable { case native = "Swift-JSON", foundation = "Foundation", yyjson = "YYJSON" }
public enum DOM { case native(JSON), foundation(Any), yyjson(YYJSONValue) }
public struct Consumption: Codable, Equatable {
    public let checksum: String
    public let nodes, keys, utf8Bytes: UInt64
}

// The pinned Canada fixture exceeds balanced's one-million numeric-work quota.
// This declared offline benchmark policy changes only that finite quota.
public func parseBenchmarkJSON(_ data: Data) throws -> JSON {
    var limits = JSONLimits.balanced
    limits[.numericWorkUnits] = 8_000_000
    return try JSONParser(options: JSONParsingOptions(limits: limits)).parse(data)
}

// These public non-inlinable functions live in a separately compiled module.
// The executable must pass each constructed value across its opaque sink boundary.
@inline(never) public func constructDOM(_ peer: Peer, _ data: Data) throws -> DOM {
    switch peer {
    case .native: return .native(try parseBenchmarkJSON(data))
    case .foundation: return .foundation(try JSONSerialization.jsonObject(with: data, options: [.fragmentsAllowed]))
    case .yyjson: return .yyjson(try YYJSONValue(data: data))
    }
}
// Full peer serialization and exact reparse are unmeasured semantic/consumption work.
@inline(never) public func canonicalDOM(_ value: DOM) throws -> JSON {
    switch value {
    case .native(let value): return value
    case .foundation(let value): return try parseBenchmarkJSON(JSONSerialization.data(withJSONObject: value, options: [.fragmentsAllowed]))
    case .yyjson(let value): return try parseBenchmarkJSON(value.data())
    }
}
@inline(never) public func decodeModel<T: Decodable>(_ type: T.Type, peer: Peer, data: Data) throws -> T {
    switch peer {
    case .native: return try JSONValueDecoder().decode(type, from: parseBenchmarkJSON(data))
    case .foundation: return try JSONDecoder().decode(type, from: data)
    case .yyjson: return try YYJSONDecoder().decode(type, from: data)
    }
}

struct Digest {
    var hash: UInt64 = 14695981039346656037
    var nodes: UInt64 = 0, keys: UInt64 = 0, utf8Bytes: UInt64 = 0
    mutating func byte(_ value: UInt8) { hash = (hash ^ UInt64(value)) &* 1099511628211 }
    mutating func count(_ value: UInt64) { for shift in stride(from: 0, to: 64, by: 8) { byte(UInt8(truncatingIfNeeded: value >> shift)) } }
    mutating func text(_ value: String) { count(UInt64(value.utf8.count)); for b in value.utf8 { byte(b); utf8Bytes += 1 } }
    mutating func visit(_ value: JSON) throws {
        nodes += 1
        switch value {
        case .null: byte(0)
        case .boolean(let value): byte(1); byte(value ? 1 : 0)
        case .number(let number): byte(2); text(try number.numericText(style: .normalized))
        case .string(let value): byte(3); text(value)
        case .array(let values): byte(4); count(UInt64(values.count)); for value in values { try visit(value) }
        case .object(let object):
            byte(5); count(UInt64(object.count))
            for member in object.sorted(by: { $0.key.string.utf8.lexicographicallyPrecedes($1.key.string.utf8) }) {
                keys += 1; text(member.key.string); try visit(member.value)
            }
        }
    }
}
@inline(never) public func consumeExact(_ value: JSON) throws -> Consumption {
    var sink = Digest(); try sink.visit(value)
    return Consumption(checksum: String(format: "%016llx", sink.hash), nodes: sink.nodes, keys: sink.keys, utf8Bytes: sink.utf8Bytes)
}
// Synthesized Encodable visits every stored DTO field. Optional nil is omitted by
// the common encoder; missing and null are the declared identical DTO projection.
@inline(never) public func consumeModel<T: Encodable>(_ value: T) throws -> Consumption {
    try consumeExact(JSONValueEncoder().encode(value))
}
public func syntheticFixture(count: Int = 1024) -> Data {
    Data(("{\"records\":[" + (0..<count).map { "{\"id\":\($0),\"title\":\"Record \($0)\",\"active\":\($0 % 2 == 0 ? "true" : "false")}" }.joined(separator: ",") + "]}").utf8)
}
public func syntheticExpected(count: Int = 1024) -> BenchEnvelope {
    BenchEnvelope(records: (0..<count).map { BenchRecord(id: Int64($0), title: "Record \($0)", active: $0 % 2 == 0) })
}
public func isDeclaredPeerRejection(_ error: Error) -> Bool {
    if let failure = error as? JSONFailure { return failure.category == .syntax || failure.category == .conversion || failure.category == .typeMismatch }
    if error is YYJSONError || error is DecodingError { return true }
    let ns = error as NSError
    return ns.domain == NSCocoaErrorDomain && ns.code == 3840
}
