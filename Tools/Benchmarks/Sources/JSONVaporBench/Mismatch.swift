// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import BenchmarkCore

struct Difference {
    let path: [[String: Any]]
    let expected, observed: JSON?
}
func memberStep(_ key: JSONKey) -> [String: Any] {
    ["kind": "member", "display": key.string,
     "utf8_hex": key.string.utf8.map { String(format: "%02x", $0) }.joined(),
     "unicode_scalars": key.string.unicodeScalars.map { String(format: "U+%04X", $0.value) }]
}
// No String-keyed map participates in traversal or member matching. UTF8 order
// is deterministic and preserves scalar spelling even for canonically equal keys.
func firstDifference(_ expected: JSON, _ observed: JSON, path: [[String: Any]] = []) -> Difference? {
    switch (expected, observed) {
    case (.null, .null): return nil
    case (.boolean(let a), .boolean(let b)): if a == b { return nil }
    case (.number(let a), .number(let b)): if a == b { return nil }
    case (.string(let a), .string(let b)): if a.utf8.elementsEqual(b.utf8) { return nil }
    case (.array(let a), .array(let b)):
        for i in 0..<min(a.count, b.count) {
            if let difference = firstDifference(a[i], b[i], path: path + [["kind":"index", "index":i]]) { return difference }
        }
        if a.count == b.count { return nil }
        let i = min(a.count, b.count)
        return Difference(path: path + [["kind":"index", "index":i]], expected: i < a.count ? a[i] : nil, observed: i < b.count ? b[i] : nil)
    case (.object(let a), .object(let b)):
        let left = a.sorted { $0.key.string.utf8.lexicographicallyPrecedes($1.key.string.utf8) }
        let right = b.sorted { $0.key.string.utf8.lexicographicallyPrecedes($1.key.string.utf8) }
        var i = 0, j = 0
        while i < left.count || j < right.count {
            if i == left.count { return Difference(path: path + [memberStep(right[j].key)], expected: nil, observed: right[j].value) }
            if j == right.count { return Difference(path: path + [memberStep(left[i].key)], expected: left[i].value, observed: nil) }
            let x = left[i], y = right[j]
            if x.key == y.key {
                if let difference = firstDifference(x.value, y.value, path: path + [memberStep(x.key)]) { return difference }
                i += 1; j += 1
            } else if x.key.string.utf8.lexicographicallyPrecedes(y.key.string.utf8) {
                return Difference(path: path + [memberStep(x.key)], expected: x.value, observed: nil)
            } else { return Difference(path: path + [memberStep(y.key)], expected: nil, observed: y.value) }
        }
        return nil
    default: break
    }
    return Difference(path: path, expected: expected, observed: observed)
}
func boundedValue(_ value: JSON?) throws -> [String: Any] {
    guard let value else { return ["kind":"absent"] }
    switch value {
    case .null: return ["kind":"null"]
    case .boolean(let b): return ["kind":"boolean", "value":b]
    case .number(let n): return ["kind":"number", "normalized_exact_decimal":try n.numericText(), "original_admitted_lexeme":n.originalLexeme.map { $0 as Any } ?? NSNull()]
    case .string(let s):
        return ["kind":"string", "utf8_bytes":s.utf8.count, "utf8_prefix_hex":s.utf8.prefix(256).map { String(format:"%02x",$0) }.joined(), "truncated":s.utf8.count > 256]
    case .array(let a): return ["kind":"array", "items":a.count]
    case .object(let o): return ["kind":"object", "members":o.count]
    }
}
func mismatchWitness(name: String, fixtureHash: String, peer: Peer, baseline: JSON, canonical: JSON) throws -> [String: Any] {
    guard let difference = firstDifference(baseline, canonical), let original = difference.expected, let changed = difference.observed else {
        throw BenchError.correctness("Expected bounded value mismatch with both leaves")
    }
    // Preserve the admitted numeric lexeme when serializing this leaf. This is
    // a reduced public-pipeline witness, not an invented original source span.
    let reduced = try JSONWriter(options: JSONWritingOptions(numberStyle: .preserved)).write(original)
    let reducedOriginal = try parseBenchmarkJSON(reduced)
    let reducedObserved = try canonicalDOM(constructDOM(peer, reduced))
    try require(firstDifference(reducedOriginal, reducedObserved) != nil, "Reduced input did not reproduce peer pipeline mismatch")
    let reducedSink = try consumeExact(reducedObserved), changedSink = try consumeExact(changed)
    try require(reducedObserved == changed && reducedSink == changedSink, "Reduced input changed the observed boundary")
    try require(reduced.count <= 1024 && difference.path.count <= 64, "Mismatch witness exceeds bounded report policy")
    return ["kind":"mismatch-witness", "status":"reproduced", "fixture":name, "fixture_sha256":fixtureHash, "peer":peer.rawValue,
            "stage":"peer-representation/serialization/exact-reparse", "attribution":"Final public pipeline difference only; no isolated parser fault or source span inferred",
            "path":difference.path, "ordering":"first differing leaf; UTF8-sorted exact scalar members, ordered arrays",
            "expected":try boundedValue(original), "observed":try boundedValue(changed),
            "reduced_control":["input_utf8":String(decoding:reduced,as:UTF8.self), "input_sha256":try sha256(reduced), "same_public_pipeline":true,
                               "expected":try boundedValue(reducedOriginal), "observed":try boundedValue(reducedObserved), "status":"reproduced"]]
}
func mismatchOracleControl(_ output: FileHandle) throws {
    let a = try parseBenchmarkJSON(Data("{\"é\":1,\"e\\u0301\":2}".utf8))
    let b = try parseBenchmarkJSON(Data("{\"é\":2,\"e\\u0301\":1}".utf8))
    guard let d = firstDifference(a,b), let step = d.path.first else { throw BenchError.correctness("Scalar mismatch oracle collapsed keys") }
    try require(step["utf8_hex"] as? String == "65cc81", "First scalar-exact key order")
    try emit(["kind":"mismatch-oracle-control", "status":"passed", "path":d.path, "expected":try boundedValue(d.expected), "observed":try boundedValue(d.observed)],to:output)
}
