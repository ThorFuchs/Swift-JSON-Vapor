// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

// Peer comparison is development-only and must never enter JSONVapor's
// production dependency graph.
let package = Package(
    name: "JSONVaporBenchmarks",
    platforms: [.macOS("27.0")],
    dependencies: [
        .package(url: "https://github.com/ThorFuchs/Swift-JSON.git", exact: "1.5.1"),
        .package(url: "https://github.com/mattt/swift-yyjson.git", exact: "0.6.0"),
    ],
    targets: [
        .executableTarget(name: "JSONVaporBench", dependencies: [
            .product(name: "JSON", package: "Swift-JSON"),
            .product(name: "YYJSON", package: "swift-yyjson"),
        ]),
    ],
    swiftLanguageModes: [.v6]
)
