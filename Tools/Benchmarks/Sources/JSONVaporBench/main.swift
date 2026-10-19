// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import BenchmarkCore

@main struct JSONVaporBench {
    static func main() {
        do { try run() }
        catch {
            do { try emit(["kind": "terminal-error", "status": "failed", "error": errorFields(error)], to: .standardError) }
            catch { FileHandle.standardError.write(Data("Unable to encode terminal diagnostic\n".utf8)); exit(70) }
            switch error { case BenchError.input: exit(65); case BenchError.usage: exit(64); case BenchError.environment: exit(69); default: exit(1) }
        }
    }
    static func run() throws {
        let arguments = Array(CommandLine.arguments.dropFirst())
        guard arguments.count % 2 == 0 else { throw BenchError.usage("Use --mode correctness|schedule|measure --root PATH --fixtures PATH --identity PATH --output PATH [--admission PATH]") }
        var args: [String: String] = [:]
        for i in stride(from: 0, to: arguments.count, by: 2) {
            guard ["--mode","--root","--fixtures","--identity","--output","--admission","--sampling-ready","--sampling-admission","--warmups","--samples","--rounds"].contains(arguments[i]), args[arguments[i]] == nil else { throw BenchError.usage("Unknown or repeated option") }
            args[arguments[i]] = arguments[i + 1]
        }
        guard let mode = args["--mode"], ["correctness","schedule","measure"].contains(mode),
              let rootPath = args["--root"], let fixturesPath = args["--fixtures"], let identityPath = args["--identity"], let outputPath = args["--output"],
              [rootPath,fixturesPath,identityPath,outputPath].allSatisfy({ $0.hasPrefix("/") }) else { throw BenchError.usage("Explicit absolute paths and valid mode required") }
        let root = URL(fileURLWithPath: rootPath), fixtureDirectory = URL(fileURLWithPath: fixturesPath)
        let identityData = try Data(contentsOf: URL(fileURLWithPath: identityPath)), identity = try JSONDecoder().decode(RunIdentity.self, from: identityData)
        let identityHash = try sha256(identityData)
        try verifyIdentity(identity, root: root)
        let fixtures = try verifiedInputs(fixtureDirectory) // All requested bytes verified before any peer decoding.
        let warmups = Int(args["--warmups"] ?? "3") ?? -1, samples = Int(args["--samples"] ?? "20") ?? -1, rounds = Int(args["--rounds"] ?? "3") ?? -1
        guard (1...10).contains(warmups), (2...100).contains(samples), (2...10).contains(rounds) else { throw BenchError.usage("Bound warmups 1...10, samples 2...100, rounds 2...10") }
        if mode == "measure" { try admitMeasurement(args["--admission"]) }
        guard !FileManager.default.fileExists(atPath: outputPath), FileManager.default.createFile(atPath: outputPath, contents: nil) else { throw BenchError.usage("Use a fresh output path") }
        let output = try FileHandle(forWritingTo: URL(fileURLWithPath: outputPath)); defer { output.closeFile() }
        let runID = UUID().uuidString
        try emit(["kind": "run", "run_id": runID, "mode": mode, "identity_sha256": identityHash, "binary_sha256": identity.binary_sha256, "model_sha256": identity.model_sha256, "options_sha256": identity.options_sha256, "clock": "DispatchTime.uptimeNanoseconds; elapsed wall time", "warmups_per_peer_per_round": warmups, "samples_per_peer_per_round": samples, "rounds": rounds, "historical_reproduction": "not-established; local Twitter DTO", "measurement_executed": mode == "measure"], to: output)
        try domainControls(output)
        try mismatchOracleControl(output)
        if let canada = fixtures["canada.json"] {
            do {
                _ = try JSONParser().parse(canada)
                throw BenchError.correctness("Pinned default-policy Canada resource witness changed")
            } catch let failure as JSONFailure where failure.category == .resource {
                try require(failure.resource?.metric == .numericWorkUnits && failure.resource?.limit == 1_000_000 && failure.resource?.attemptedUsage == 1_000_001, "Unexpected default-policy resource boundary")
                try emit(["kind": "resource-policy-control", "fixture": "canada.json", "peer": "Swift-JSON", "status": "passed", "default_policy": "balanced", "error": errorFields(failure), "benchmark_override": "numericWorkUnits=8000000; all other balanced limits unchanged"], to: output)
            }
        }
        var works: [Work] = []
        for spec in fixtureSpecs {
            guard let data = fixtures[spec.file] else { throw BenchError.input("Verified input not retained") }
            works += try domGate(name: spec.file, data: data, fixtureHash: spec.sha256, modelHash: "none; complete DOM", output: output,
                                binding: ["binary_sha256":identity.binary_sha256, "options_sha256":identity.options_sha256, "source_identity_sha256":identityHash, "peer_identities":identity.peers])
        }
        let synthetic = syntheticFixture()
        works += try typedGate(type: BenchEnvelope.self, lane: "B2-S", name: "synthetic-1024", data: synthetic, reference: syntheticExpected(), fixtureHash: sha256(synthetic), modelHash: identity.model_sha256, output: output,
            wrap: { .synthetic($0) }, unwrap: { if case .synthetic(let value) = $0 { return value }; return nil })
        guard let twitter = fixtures["twitter.json"] else { throw BenchError.input("Missing verified twitter") }
        let reference = try decodeModel(TwitterResponse.self, peer: .foundation, data: twitter)
        try require(reference.statuses.count == 100 && reference.search_metadata.count == 100, "Twitter model coverage count")
        works += try typedGate(type: TwitterResponse.self, lane: "B2-T", name: "twitter.json", data: twitter, reference: reference, fixtureHash: fixtureSpecs[0].sha256, modelHash: identity.model_sha256, output: output,
            wrap: { .twitter($0) }, unwrap: { if case .twitter(let value) = $0 { return value }; return nil })
        try emit(["kind": "exclusions", "NewCodable": "not-run; independent pinned compiled adapter absent", "schema": "not-run", "HTTP": "not-run", "CPU_allocations_instructions": "not-measured", "V1_safety_Linux_CI": "unchanged open gates"], to: output)
        var sequence = 0
        if mode == "measure" {
            guard let ready = args["--sampling-ready"], let sampling = args["--sampling-admission"], ready.hasPrefix("/"), sampling.hasPrefix("/") else { throw BenchError.usage("Measurement requires explicit sampling handshake paths") }
            let readyData = try jsonData(["run_id":runID, "binary_sha256":identity.binary_sha256, "identity_sha256":identityHash, "unix_time":Date().timeIntervalSince1970])
            try readyData.write(to: URL(fileURLWithPath: ready), options: .withoutOverwriting)
            let deadline = Date().addingTimeInterval(20)
            while !FileManager.default.fileExists(atPath: sampling) && Date() < deadline { Thread.sleep(forTimeInterval: 0.05) }
            try admitMeasurement(sampling, runID: runID, binaryHash: identity.binary_sha256)
            let approvalHash = try sha256(Data(contentsOf: URL(fileURLWithPath: sampling)))
            try emit(["kind":"sampling-start", "run_id":runID, "admission_sha256":approvalHash, "unix_time":Date().timeIntervalSince1970],to:output)
        }
        if mode != "correctness" {
            let groupNames = Array(Set(works.map { $0.lane + ":" + $0.fixture })).sorted()
            for round in 0..<rounds {
                for (phase, count) in [("warmup",warmups),("sample",samples)] {
                    for sample in 0..<count {
                        for group in groupNames {
                            let peers = works.filter { $0.lane + ":" + $0.fixture == group }
                            for order in peers.indices {
                                let work = peers[(round + sample + order) % peers.count]
                                var row: [String: Any] = ["kind": mode == "schedule" ? "schedule" : "raw", "status": mode == "schedule" ? "planned-not-executed" : "eligible", "run_id": runID, "round": round, "phase": phase, "sample": sample, "order": order, "sequence": sequence, "lane": work.lane, "fixture": work.fixture, "fixture_sha256": work.fixtureHash, "model_sha256": work.modelHash, "options_sha256": identity.options_sha256, "binary_sha256": identity.binary_sha256, "source_identity_sha256": identityHash, "peer": work.peer.rawValue, "peer_identity": identity.peers[work.peer.rawValue] ?? identity.toolchain, "work_units": 1, "unit": "nanoseconds wall-clock"]
                                if mode == "measure" {
                                    let start = DispatchTime.now().uptimeNanoseconds
                                    do {
                                        let value = try work.construct()
                                        let end = DispatchTime.now().uptimeNanoseconds
                                        row["duration_nanoseconds"] = end - start
                                        let consumed = try work.consume(value) // Full observable sink is outside interval.
                                        try require(consumed == work.expected, "Consumed output changed")
                                        row["observed"] = consumptionFields(consumed)
                                    } catch {
                                        if row["duration_nanoseconds"] == nil { row["duration_nanoseconds"] = DispatchTime.now().uptimeNanoseconds - start; row["failure_clock_scope"] = "elapsed to constructor failure" }
                                        row["observed"] = NSNull()
                                        row["status"] = "failed"; row["error"] = peerError(error); try emit(row, to: output); throw error
                                    }
                                }
                                try emit(row, to: output); sequence += 1
                            }
                        }
                    }
                }
            }
        }
        try verifyIdentity(identity, root: root)
        _ = try verifiedInputs(fixtureDirectory)
        try emit(["kind": "completion", "status": "passed", "run_id":runID, "identity_sha256":identityHash, "binary_sha256":identity.binary_sha256, "model_sha256":identity.model_sha256, "options_sha256":identity.options_sha256, "eligible_work_peer_pairs": works.count, "correctness_executed": true, "scheduled_or_raw_rows": sequence, "measurement_executed": mode == "measure", "frozen_inputs_verified_after": true], to: output)
        try output.synchronize()
        print("BENCHMARK \(mode) PASS: \(works.count) eligible work/peer pairs; \(sequence) \(mode == "measure" ? "raw" : "planned") rows")
    }
    static func admitMeasurement(_ path: String?, runID: String? = nil, binaryHash: String? = nil) throws {
        guard let path, path.hasPrefix("/") else { throw BenchError.environment("Measurement requires a fresh external host admission receipt") }
        let object = try JSONSerialization.jsonObject(with: Data(contentsOf: URL(fileURLWithPath: path)))
        guard let row = object as? [String: Any], row["status"] as? String == "admitted", let time = row["unix_time"] as? Double,
              Date().timeIntervalSince1970 - time >= 0, Date().timeIntervalSince1970 - time < 60,
              row["logical_cpus"] as? Int == ProcessInfo.processInfo.processorCount,
              row["native_architecture"] as? String == "arm64" else { throw BenchError.environment("Host admission absent/stale/unsupported; no timing executed") }
        if let runID, let binaryHash {
            guard row["run_id"] as? String == runID, row["binary_sha256"] as? String == binaryHash else { throw BenchError.environment("Sampling approval belongs to another run/binary") }
        }
    }
}
