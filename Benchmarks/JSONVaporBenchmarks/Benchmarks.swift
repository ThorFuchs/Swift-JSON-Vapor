// SPDX-License-Identifier: Apache-2.0
import Benchmark
import Foundation
import HTTPTypes
import JSONVapor
import Vapor

// Mirrors Vapor's `content.*` coder benchmarks (Benchmarks/VaporBenchmarks/ContentBenchmarks.swift)
// at the ContentEncoder/ContentDecoder boundary: Vapor's default JSON coder versus JSONVaporContentCoder.
// Names: "content.<operation>-<fixture>.<coder>".
// BENCHMARK_MODE=counts (default): malloc counts only, deterministic enough to gate PRs on shared
// runners (instruction counts vary there). time: wall clock, informative.

struct Item: Codable, Equatable, Sendable {
    let id: Int
    let name: String
    let price: Double
    let tags: [String]
}

private func makeItem(_ index: Int = 1) -> Item {
    Item(id: index, name: "Widget \(index)", price: Double(index * 100 + 99) / 100, tags: ["a", "b", "c"])
}

private struct Coder: Sendable {
    let id: String
    let encoder: any ContentEncoder
    let decoder: any ContentDecoder
}

private let coders: [Coder] = [
    // Vapor 5's default registration for application/json.
    Coder(id: "vapor-default", encoder: JSONEncoder.custom(dates: .iso8601), decoder: JSONDecoder.custom(dates: .iso8601)),
    Coder(id: "jsonvapor", encoder: JSONVaporContentCoder(), decoder: JSONVaporContentCoder()),
]

private func configure() {
    let mode = ProcessInfo.processInfo.environment["BENCHMARK_MODE"] ?? "counts"
    switch mode {
    case "counts":
        Benchmark.defaultConfiguration = .init(
            metrics: [.mallocCountTotal], warmupIterations: 3, scalingFactor: .one,
            maxDuration: .seconds(2), maxIterations: 500,
            thresholds: [.mallocCountTotal: .init(relative: [.p90: 2])])
    case "time":
        Benchmark.defaultConfiguration = .init(
            metrics: [.wallClock, .throughput], warmupIterations: 5, scalingFactor: .one,
            maxDuration: .seconds(3), maxIterations: 5_000)
    case "smoke":
        Benchmark.defaultConfiguration = .init(
            metrics: [.wallClock], warmupIterations: 0, scalingFactor: .one, maxDuration: .seconds(1), maxIterations: 1)
    default:
        preconditionFailure("Unknown BENCHMARK_MODE '\(mode)'; use counts, time or smoke.")
    }
}

private func register<T: Codable & Equatable & Sendable>(_ fixture: String, _ value: T) {
    let canonical = try! Foundation.JSONEncoder().encode(value)
    for coder in coders {
        // Correctness first: both directions must round-trip before timing.
        var body = Data(), headers = HTTPFields()
        try! coder.encoder.encode(value, to: &body, headers: &headers, userInfo: [:])
        precondition(try! Foundation.JSONDecoder().decode(T.self, from: body) == value, "\(coder.id) encode mismatch")
        precondition(try! coder.decoder.decode(T.self, from: canonical, headers: HTTPFields(), userInfo: [:]) == value,
                     "\(coder.id) decode mismatch")

        Benchmark("content.encode-\(fixture).\(coder.id)") { benchmark in
            for _ in benchmark.scaledIterations {
                var body = Data(), headers = HTTPFields()
                try coder.encoder.encode(value, to: &body, headers: &headers, userInfo: [:])
                blackHole(body)
            }
        }
        Benchmark("content.decode-\(fixture).\(coder.id)") { benchmark in
            for _ in benchmark.scaledIterations {
                blackHole(try coder.decoder.decode(T.self, from: canonical, headers: HTTPFields(), userInfo: [:]))
            }
        }
    }
}

let benchmarks: @Sendable () -> Void = {
    configure()
    register("single-item", makeItem())
    register("array-of-100", (1...100).map(makeItem))
}
