// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

// Standalone benchmark package (same layout and harness as Vapor's own Benchmarks/),
// so the JSONVapor library gains no dependency.
let package = Package(
    name: "swift-json-vapor-benchmarks",
    platforms: [.macOS("27.0")],
    dependencies: [
        .package(name: "Swift-JSON-Vapor", path: ".."),
        .package(url: "https://github.com/vapor/vapor.git", from: "5.0.0-beta.6", traits: []),
        .package(url: "https://github.com/ordo-one/benchmark", exact: "1.43.4"),
    ],
    targets: [
        .executableTarget(
            name: "JSONVaporBenchmarks",
            dependencies: [
                .product(name: "JSONVapor", package: "Swift-JSON-Vapor"),
                .product(name: "Vapor", package: "vapor"),
                .product(name: "Benchmark", package: "benchmark"),
            ],
            path: "JSONVaporBenchmarks",
            plugins: [.plugin(name: "BenchmarkPlugin", package: "benchmark")]
        )
    ],
    swiftLanguageModes: [.v6]
)
