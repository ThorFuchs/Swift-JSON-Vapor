// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

// Peer comparison is development-only and must never enter JSONVapor's
// production dependency graph.
let package = Package(
    name: "JSONVaporBenchmarks",
    platforms: [.macOS("27.0")],
    dependencies: [
        .package(url: "https://github.com/ThorFuchs/Swift-JSON.git", exact: "1.7.0"),
        .package(url: "https://github.com/mattt/swift-yyjson.git", exact: "0.6.0"),
    ],
    targets: [
        .target(name: "BenchmarkCore", dependencies: [
            .product(name: "JSON", package: "Swift-JSON"),
            .product(name: "YYJSON", package: "swift-yyjson"),
        ]),
        .executableTarget(name: "JSONVaporBench", dependencies: ["BenchmarkCore", .product(name: "JSON", package: "Swift-JSON")]),
    ],
    swiftLanguageModes: [.v6]
)
