// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSON
import YYJSON

// Narrow fixture-based microbenchmark, not a replacement for EngineBench.
// No measured values are embedded in this repository. Output is JSONL.

struct BenchRecord: Codable, Equatable { let id: Int; let title: String; let active: Bool }
struct BenchEnvelope: Codable, Equatable { let records: [BenchRecord] }

struct Row: Encodable {
    let fixture: String
    let mode: String
    let engine: String
    let status: String
    let samples: Int
    let p50Nanoseconds: UInt64?
    let p90Nanoseconds: UInt64?
    let note: String
}

@inline(never)
func retainResult<T>(_ result: T) { withExtendedLifetime(result) {} }

func measure(samples: Int, warmup: Int = 3, _ work: () throws -> Void) throws -> (UInt64, UInt64) {
    for _ in 0..<warmup { try work() }
    var timings: [UInt64] = []
    timings.reserveCapacity(samples)
    for _ in 0..<samples {
        let start = DispatchTime.now().uptimeNanoseconds
        try work()
        timings.append(DispatchTime.now().uptimeNanoseconds - start)
    }
    timings.sort()
    return (timings[(timings.count-1)/2], timings[((timings.count-1)*9)/10])
}

func emit(_ row: Row) throws {
    let data = try JSONEncoder().encode(row)
    guard let line = String(data: data, encoding: .utf8) else { throw NSError(domain:"OutputEncoding",code:1) }
    print(line)
}

func syntheticTypedFixture(count: Int) -> Data {
    var pieces: [String] = []
    pieces.reserveCapacity(count)
    for i in 0..<count {
        pieces.append("{\"id\":\(i),\"title\":\"Record \(i)\",\"active\":\(i % 2 == 0 ? "true" : "false")}")
    }
    return Data(("{\"records\":[" + pieces.joined(separator:",") + "]}").utf8)
}

func runDOM(fixture: String, bytes: Data, iterations: Int) throws {
    let parser = JSONParser()
    let baseline = try parser.parse(bytes)

    // Compatibility gate: byte equality is intentionally NOT required because
    // serializers may choose different key ordering/number spelling. Exact
    // semantic equality is checked by reparsing each peer's serialization.
    var runs: [(String, String, () throws -> Void)] = []
    runs.append(("Swift-JSON", "eligible", {
        let value = try parser.parse(bytes)
        retainResult(value)
    }))

    do {
        let foundation = try JSONSerialization.jsonObject(with: bytes, options: [.fragmentsAllowed])
        let encoded = try JSONSerialization.data(withJSONObject: foundation, options: [.fragmentsAllowed])
        let projected = try parser.parse(encoded)
        if baseline == projected {
            runs.append(("Foundation-JSONSerialization", "eligible", {
                let result = try JSONSerialization.jsonObject(with: bytes, options: [.fragmentsAllowed])
                retainResult(result)
            }))
        } else {
            try emit(Row(fixture: fixture,mode:"DOM",engine:"Foundation-JSONSerialization",status:"incompatible",samples:0,p50Nanoseconds:nil,p90Nanoseconds:nil,note:"Exact semantic round trip differs; comparison disallowed"))
        }
    } catch {
        try emit(Row(fixture: fixture,mode:"DOM",engine:"Foundation-JSONSerialization",status:"incompatible",samples:0,p50Nanoseconds:nil,p90Nanoseconds:nil,note:"Peer rejects or fails exact semantic parity"))
    }

    do {
        let candidate = try YYJSONValue(data: bytes)
        let projected = try parser.parse(candidate.data())
        if baseline == projected {
            runs.append(("YYJSONValue", "eligible", {
                let value = try YYJSONValue(data: bytes)
                retainResult(value)
            }))
        } else {
            try emit(Row(fixture: fixture,mode:"DOM",engine:"YYJSONValue",status:"incompatible",samples:0,p50Nanoseconds:nil,p90Nanoseconds:nil,note:"Exact semantic round trip differs; comparison disallowed"))
        }
    } catch {
        try emit(Row(fixture: fixture,mode:"DOM",engine:"YYJSONValue",status:"incompatible",samples:0,p50Nanoseconds:nil,p90Nanoseconds:nil,note:"Peer rejects or fails exact semantic parity"))
    }

    // Deterministic iteration order is disclosed; rotate engines across future
    // benchmark qualification if material warm/cold/cache drift is observed.
    for (name, status, work) in runs {
        let (p50,p90) = try measure(samples:iterations,work)
        try emit(Row(fixture:fixture,mode:"DOM",engine:name,status:status,samples:iterations,p50Nanoseconds:p50,p90Nanoseconds:p90,note:"Parser/value-construction path; no Codable"))
    }
}

func runCodable(iterations: Int, count: Int) throws {
    let bytes = syntheticTypedFixture(count:count)
    let foundation = try JSONDecoder().decode(BenchEnvelope.self,from:bytes)
    let native = try JSONValueDecoder().decode(BenchEnvelope.self,from:JSONParser().parse(bytes))
    let yy = try YYJSONDecoder().decode(BenchEnvelope.self,from:bytes)
    guard foundation == native && foundation == yy else {
        throw NSError(domain:"TypedParityFailure",code:2)
    }
    let actions: [(String, () throws -> Void)] = [
        ("Swift-JSON", { let value = try JSONValueDecoder().decode(BenchEnvelope.self,from:JSONParser().parse(bytes)); retainResult(value) }),
        ("Foundation-JSONDecoder", { let value = try JSONDecoder().decode(BenchEnvelope.self,from:bytes); retainResult(value) }),
        ("YYJSONDecoder", { let value = try YYJSONDecoder().decode(BenchEnvelope.self,from:bytes); retainResult(value) }),
    ]
    for (name, work) in actions {
        let (p50,p90) = try measure(samples:iterations,work)
        try emit(Row(fixture:"synthetic-typed-\(count)",mode:"Codable-decode",engine:name,status:"eligible",samples:iterations,p50Nanoseconds:p50,p90Nanoseconds:p90,note:"Same Swift model; complete bytes-to-model path"))
    }
    try emit(Row(fixture:"synthetic-typed-\(count)",mode:"Codable-decode",engine:"NewJSONDecoder",status:"not-run",samples:0,p50Nanoseconds:nil,p90Nanoseconds:nil,note:"Experimental external peer requires explicit separately qualified toolchain/target adapter"))
}

@main
struct JSONVaporBench {
    static func main() throws {
        let args = CommandLine.arguments
        guard args.count >= 3 else {
            FileHandle.standardError.write(Data("Usage: JSONVaporBench <fixture-directory> <iterations>=10\n".utf8))
            throw NSError(domain:"Usage",code:64)
        }
        guard let n = Int(args[2]), n >= 1, n <= 500 else {
            throw NSError(domain:"InvalidSampleCount",code:64)
        }
        for fixture in ["twitter.json", "citm_catalog.json", "canada.json"] {
            let url = URL(fileURLWithPath:args[1]).appendingPathComponent(fixture)
            let data = try Data(contentsOf:url)
            try runDOM(fixture:fixture,bytes:data,iterations:n)
        }
        try runCodable(iterations:n,count:1024)
    }
}
