// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import BenchmarkCore

enum Product { case dom(DOM), synthetic(BenchEnvelope), twitter(TwitterResponse) }
struct Work {
    let lane, fixture, fixtureHash, modelHash: String
    let peer: Peer
    let expected: Consumption
    let construct: () throws -> Product
    let consume: (Product) throws -> Consumption
}
func consumptionFields(_ value: Consumption) -> [String: Any] {
    ["checksum": value.checksum, "nodes": value.nodes, "keys": value.keys, "utf8_bytes": value.utf8Bytes]
}
func peerError(_ error: Error) -> [String: Any] {
    if let failure = error as? JSONFailure { return ["error_type": "JSONFailure", "category": failure.category.rawValue, "code": failure.code.rawValue] }
    if error is DecodingError { return ["error_type": "DecodingError", "category": "model-decode"] }
    let ns = error as NSError
    return ["error_type": String(reflecting: type(of: error)), "domain": ns.domain, "code": ns.code]
}
func domGate(name: String, data: Data, fixtureHash: String, modelHash: String, output: FileHandle, controls: Bool = false, binding: [String: Any] = [:]) throws -> [Work] {
    let baseline = try parseBenchmarkJSON(data), expected = try consumeExact(baseline)
    var jobs: [Work] = []
    for peer in Peer.allCases {
        var stage = "peer-parse"
        var row: [String: Any] = ["kind": controls ? "domain-control" : "correctness", "lane": "B1", "fixture": name, "fixture_sha256": fixtureHash, "peer": peer.rawValue, "work_boundary": "same bytes -> owned parser/value; semantic roundtrip and full consumption outside interval"]
        do {
            let parsed = try constructDOM(peer, data)
            stage = "peer-representation/serialization/exact-reparse"
            let canonical = try canonicalDOM(parsed)
            let consumed = try consumeExact(canonical)
            row["observed"] = consumptionFields(consumed); row["expected"] = consumptionFields(expected)
            if baseline != canonical || consumed != expected {
                row["status"] = "incompatible"; row["classification"] = "peer representation/serializer roundtrip differs; parser attribution not established"
                if !controls {
                    var witness = try mismatchWitness(name: name, fixtureHash: fixtureHash, peer: peer, baseline: baseline, canonical: canonical)
                    witness["identity"] = binding
                    try emit(witness, to: output)
                }
            } else {
                row["status"] = "eligible"
                jobs.append(Work(lane: "B1", fixture: name, fixtureHash: fixtureHash, modelHash: modelHash, peer: peer, expected: expected,
                    construct: { .dom(try constructDOM(peer, data)) },
                    consume: { value in
                        guard case .dom(let dom) = value else { throw BenchError.correctness("DOM work type") }
                        let candidate = try canonicalDOM(dom)
                        try require(candidate == baseline, "Full DOM roundtrip changed")
                        return try consumeExact(candidate)
                    }))
            }
        } catch {
            row["stage"] = stage; row["error"] = peerError(error)
            if let failure = error as? JSONFailure, failure.category != .syntax { row["status"] = "failed"; try emit(row, to: output); throw error }
            if peer == .native { row["status"] = "failed"; try emit(row, to: output); throw error }
            guard isDeclaredPeerRejection(error) else { row["status"] = "failed"; try emit(row, to: output); throw error }
            row["status"] = stage == "peer-parse" ? "unsupported" : "incompatible"
            row["classification"] = stage == "peer-parse" ? "peer rejected input; excluded" : "serialization/exact readmission failed; no parser fault inferred"
        }
        try emit(row, to: output)
    }
    return jobs
}
func typedGate<T: Codable & Equatable>(type: T.Type, lane: String, name: String, data: Data, reference: T, fixtureHash: String, modelHash: String, output: FileHandle,
                                      wrap: @escaping (T) -> Product, unwrap: @escaping (Product) -> T?) throws -> [Work] {
    let expected = try consumeModel(reference)
    var jobs: [Work] = []
    for peer in Peer.allCases {
        let value: T
        do { value = try decodeModel(type, peer: peer, data: data) }
        catch { try emit(["kind":"correctness","lane":lane,"fixture":name,"peer":peer.rawValue,"status":"failed","stage":"model-decode","error":peerError(error)],to:output); throw error }
        let observed = try consumeModel(value)
        try require(value == reference && observed == expected, "Full DTO equality/checksum differs: " + peer.rawValue)
        try emit(["kind": "correctness", "lane": lane, "fixture": name, "fixture_sha256": fixtureHash, "model_sha256": modelHash,
                  "peer": peer.rawValue, "status": "eligible", "full_dto_equal": true, "observed": consumptionFields(observed),
                  "work_boundary": "same complete bytes -> identical Swift DTO; default strict/lossless peer options; consumption/equality outside interval"], to: output)
        jobs.append(Work(lane: lane, fixture: name, fixtureHash: fixtureHash, modelHash: modelHash, peer: peer, expected: expected,
                         construct: { wrap(try decodeModel(type, peer: peer, data: data)) },
                         consume: { product in
                             guard let result = unwrap(product) else { throw BenchError.correctness("DTO work type") }
                             try require(result == reference, "Full DTO changed")
                             return try consumeModel(result)
                         }))
    }
    return jobs
}
struct DoubleBox: Codable { let value: Double }
struct IntBox: Codable { let value: Int64 }
func domainControls(_ output: FileHandle) throws {
    let valid: [(String, String)] = [
        ("large-adjacent-a", "9007199254740993"), ("large-adjacent-b", "9007199254740992"),
        ("uint64-max", "18446744073709551615"), ("above-uint64", "18446744073709551616"),
        ("fraction", "0.1"), ("exponent", "1e400"), ("negative-zero", "-0"), ("zero", "0"),
        ("scalar-keys", "{\"é\":1,\"e\\u0301\":2}"), ("null", "{\"present\":null}"), ("absent", "{}"),
        ("unicode", "[\"é\",\"e\\u0301\",\"🧪\",\"a\\u0000b\"]"),
        ("heterogeneous", "{\"array\":[true,null,1,{\"x\":\"quoted\\\"\\\\\"}]}")]
    var exacts: [String: JSON] = [:], checks: [String: Consumption] = [:]
    for (name, text) in valid {
        let data = Data(text.utf8), value = try JSONParser().parse(data)
        exacts[name] = value; checks[name] = try consumeExact(value)
        _ = try domGate(name: "control-" + name, data: data, fixtureHash: sha256(data), modelHash: "exact-domain-v1", output: output, controls: true)
    }
    try require(exacts["large-adjacent-a"] != exacts["large-adjacent-b"] && checks["large-adjacent-a"] != checks["large-adjacent-b"], "Large integer distinction lost")
    try require(exacts["negative-zero"] == exacts["zero"] && checks["negative-zero"] == checks["zero"], "Mathematical zero identity changed")
    try require(exacts["null"] != exacts["absent"] && checks["null"] != checks["absent"], "Null/absence distinction lost")
    guard case .object(let keys)? = exacts["scalar-keys"] else { throw BenchError.correctness("Scalar-key object missing") }
    try require(keys.count == 2 && keys[0].key != keys[1].key, "Scalar-distinct key identity erased")
    let composed = try consumeExact(.string("é")), decomposed = try consumeExact(.string("e\u{0301}"))
    try require(composed != decomposed, "Sink normalized Unicode scalars")
    try require(try consumeExact(JSONParser().parse(Data("1.0".utf8))) == consumeExact(JSONParser().parse(Data("1e0".utf8))), "Numeric normalization differs")
    for (name, data) in [("duplicate-decoded-key", Data("{\"a\":1,\"\\u0061\":2}".utf8)), ("second-document", Data("{} {}".utf8)), ("invalid-utf8", Data([34,255,34])), ("unpaired-surrogate", Data("\"\\uD800\"".utf8)), ("nonfinite", Data("NaN".utf8))] {
        do { _ = try JSONParser().parse(data); throw BenchError.correctness("Exact parser accepted " + name) }
        catch let failure as JSONFailure {
            try require(failure.category == .syntax, "Resource/operational failure cannot pass syntax control")
            try emit(["kind": "domain-control", "fixture": name, "peer": Peer.native.rawValue, "status": "passed-strict-rejection", "error": peerError(failure)], to: output)
        }
        for peer in [Peer.foundation, .yyjson] {
            var stage = "peer-parse"
            do {
                let value = try constructDOM(peer, data)
                stage = "peer-serialization/exact-readmission"
                let consumed = try consumeExact(canonicalDOM(value))
                try emit(["kind": "domain-control", "fixture": name, "peer": peer.rawValue, "status": "incompatible-strict-admission", "observed": consumptionFields(consumed)], to: output)
            } catch {
                guard isDeclaredPeerRejection(error) else { throw error }
                try emit(["kind": "domain-control", "fixture": name, "peer": peer.rawValue, "status": stage == "peer-parse" ? "rejected" : "accepted-peer-but-exact-readmission-rejected", "stage": stage, "error": peerError(error)], to: output)
            }
        }
    }
    let fraction = try JSONNumber(parsing: "0.1")
    do { _ = try fraction.doubleValue(policy: .exact); throw BenchError.correctness("0.1 unexpectedly exact binary64") }
    catch let failure as JSONFailure { try require(failure.category == .conversion, "Exact projection classification") }
    try require(try fraction.doubleValue(policy: .rounded) == 0.1, "Rounded projection differs")
    for peer in Peer.allCases {
        let value = try decodeModel(DoubleBox.self, peer: peer, data: Data("{\"value\":0.1}".utf8))
        try require(value.value == 0.1 && value.value.isFinite, "Declared binary64 projection differs")
        try emit(["kind": "typed-domain-control", "peer": peer.rawValue, "fixture": "binary64-0.1", "status": "passed-rounded-projection", "double_bit_pattern": String(value.value.bitPattern)], to: output)
        for source in ["{\"value\":1e400}", "{\"value\":18446744073709551616}"] {
            var accepted = false
            do {
                if source.contains("1e400") { _ = try decodeModel(DoubleBox.self, peer: peer, data: Data(source.utf8)) }
                else { _ = try decodeModel(IntBox.self, peer: peer, data: Data(source.utf8)) }
                accepted = true
            } catch {
                guard isDeclaredPeerRejection(error) else { throw error }
                try emit(["kind": "typed-domain-control", "peer": peer.rawValue, "fixture_sha256": sha256(Data(source.utf8)), "status": "rejected-unrepresentable", "error": peerError(error)], to: output) }
            try require(!accepted, "Peer accepted unrepresentable requested scalar")
        }
    }
    do { _ = try decodeModel([String: Int].self, peer: .native, data: Data("{\"é\":1,\"e\\u0301\":2}".utf8)); throw BenchError.correctness("Exact-to-String dictionary key collision accepted") }
    catch DecodingError.dataCorrupted(let context) {
        try require(context.debugDescription.contains("scalar-distinct") && context.codingPath.isEmpty, "Specific String dictionary projection rejection")
        try emit(["kind":"typed-domain-control","peer":Peer.native.rawValue,"fixture":"scalar-distinct-String-dictionary","status":"passed-projection-rejection","error_type":"DecodingError.dataCorrupted"],to:output)
    }
    try emit(["kind": "oracle-controls", "status": "passed", "scalar_keys": 2, "number_zero_policy": "mathematical zero", "consumption": "full typed framing, scalar UTF8, normalized exact decimals, sorted scalar keys, array order; FNV1a64 is noncryptographic"], to: output)
}
