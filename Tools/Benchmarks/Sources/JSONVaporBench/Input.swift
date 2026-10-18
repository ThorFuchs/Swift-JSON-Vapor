// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
#if canImport(CryptoKit)
import CryptoKit
#endif

enum BenchError: Error { case input(String), correctness(String), environment(String), usage(String) }
func sha256(_ data: Data) throws -> String {
    #if canImport(CryptoKit)
    return SHA256.hash(data: data).map { String(format: "%02x", $0) }.joined()
    #else
    throw BenchError.environment("Native SHA-256 prerequisite is unqualified on this host")
    #endif
}
func gitBlob(_ data: Data) throws -> String {
    #if canImport(CryptoKit)
    return Insecure.SHA1.hash(data: Data("blob \(data.count)\0".utf8) + data).map { String(format: "%02x", $0) }.joined()
    #else
    throw BenchError.environment("Native Git-blob prerequisite is unqualified on this host")
    #endif
}
struct FixtureSpec: Codable, Sendable {
    let file, path: String
    let size_bytes: Int
    let git_blob_sha1, sha256: String
}
let fixtureSpecs = [
    FixtureSpec(file: "twitter.json", path: "data/twitter.json", size_bytes: 631514, git_blob_sha1: "137fb516252d6941523cdbd0d8acf81e5d286bab", sha256: "a08b769f32b95f426cbc3abafcec65c1a19d3eb544d4ddf320eae142c99efc5d"),
    FixtureSpec(file: "citm_catalog.json", path: "data/citm_catalog.json", size_bytes: 1727204, git_blob_sha1: "245fdbbedf478e0094ce25ad8f771c2b9031320c", sha256: "a73e7a883f6ea8de113dff59702975e60119b4b58d451d518a929f31c92e2059"),
    FixtureSpec(file: "canada.json", path: "data/canada.json", size_bytes: 2251051, git_blob_sha1: "04f63b405b2ad0826a19b6e7290b19227e7c772d", sha256: "f83b3b354030d5dd58740c68ac4fecef64cb730a0d12a90362a7f23077f50d78")
]
struct FixtureManifest: Decodable { let source, commit: String; let fixtures: [FixtureSpec] }
struct RunIdentity: Codable {
    let binary, binary_sha256: String
    let files: [String: String]
    let peers: [String: String]
    let model_sha256, options_sha256, toolchain: String
}
func verifiedInputs(_ directory: URL) throws -> [String: Data] {
    guard FileManager.default.fileExists(atPath: directory.appendingPathComponent("VERIFIED.json").path) else { throw BenchError.input("Missing VERIFIED.json; use explicit preparation, no fetch attempted") }
    let manifest = try JSONDecoder().decode(FixtureManifest.self, from: Data(contentsOf: directory.appendingPathComponent("VERIFIED.json")))
    guard manifest.source == "https://github.com/miloyip/nativejson-benchmark", manifest.commit == "478d5727c2a4048e835a29c65adecc7d795360d5", manifest.fixtures.count == 3 else { throw BenchError.input("Wrong fixture provenance") }
    var result: [String: Data] = [:]
    for spec in fixtureSpecs {
        let records = manifest.fixtures.filter { $0.file == spec.file }
        guard records.count == 1, let recorded = records.first,
              recorded.path == spec.path, recorded.size_bytes == spec.size_bytes,
              recorded.sha256 == spec.sha256, recorded.git_blob_sha1 == spec.git_blob_sha1 else { throw BenchError.input("Fixture manifest identity differs: " + spec.file) }
        let path = directory.appendingPathComponent(spec.file)
        guard FileManager.default.fileExists(atPath: path.path) else { throw BenchError.input("Missing fixture: " + spec.file) }
        let data = try Data(contentsOf: path)
        guard data.count == spec.size_bytes, try sha256(data) == spec.sha256, try gitBlob(data) == spec.git_blob_sha1 else { throw BenchError.input("Modified/truncated fixture: " + spec.file) }
        result[spec.file] = data
    }
    return result
}
func verifyIdentity(_ identity: RunIdentity, root: URL) throws {
    guard identity.files.count >= 6, identity.peers["Swift-JSON"] == "1.5.1@0dc4e1991e8320edcbc666d4f5bac1b13e181b01", identity.peers["YYJSON"] == "0.6.0@ecccc733f4817f483f79db348f34237c39a6bcce" else { throw BenchError.input("Incomplete source/peer identity") }
    for (path, hash) in identity.files {
        guard !path.hasPrefix("/"), !path.split(separator: "/").contains("..") else { throw BenchError.input("Unsafe identity path") }
        guard try sha256(Data(contentsOf: root.appendingPathComponent(path))) == hash else { throw BenchError.input("Frozen source/model/options/lock changed: " + path) }
    }
    guard try sha256(Data(contentsOf: URL(fileURLWithPath: identity.binary))) == identity.binary_sha256,
          URL(fileURLWithPath: CommandLine.arguments[0]).standardizedFileURL.path == URL(fileURLWithPath: identity.binary).standardizedFileURL.path else { throw BenchError.input("Executable identity changed") }
}
func errorFields(_ error: Error) -> [String: Any] {
    if let failure = error as? JSONFailure {
        var fields: [String: Any] = ["category": failure.category.rawValue, "code": failure.code.rawValue, "error_type": "JSONFailure"]
        if let resource = failure.resource {
            fields["resource"] = ["domain": resource.domain.rawValue, "metric": resource.metric.rawValue, "limit": resource.limit, "attempted_usage": resource.attemptedUsage.map { $0 as Any } ?? NSNull(), "overflow": resource.overflow]
        }
        return fields
    }
    switch error {
    case BenchError.input(let message): return ["category": "input", "message": message]
    case BenchError.correctness(let message): return ["category": "correctness", "message": message]
    case BenchError.environment(let message): return ["category": "environment", "message": message]
    case BenchError.usage(let message): return ["category": "usage", "message": message]
    default: return ["category": "unexpected-operation", "error_type": String(reflecting: type(of: error))]
    }
}
func jsonData(_ value: Any) throws -> Data { try JSONSerialization.data(withJSONObject: value, options: [.sortedKeys, .fragmentsAllowed]) }
func emit(_ row: [String: Any], to output: FileHandle) throws { try output.write(contentsOf: jsonData(row) + Data([10])) }
func require(_ condition: @autoclosure () throws -> Bool, _ message: String) throws { if try !condition() { throw BenchError.correctness(message) } }
