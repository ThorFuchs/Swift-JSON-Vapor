// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

// Vapor 4 line (1.x). The Vapor 5 line (2.x) lives on `main`.
let package = Package(
    name: "Swift-JSON-Vapor",
    // Swift-JSON requires macOS 15; Linux is the primary platform.
    platforms: [.macOS(.v15)],
    products: [
        .library(name: "JSONVapor", targets: ["JSONVapor"]),
    ],
    dependencies: [
        .package(url: "https://github.com/ThorFuchs/Swift-JSON.git", from: "2.1.0"),
        .package(url: "https://github.com/vapor/vapor.git", from: "4.122.0"),
    ],
    targets: [
        .target(name: "JSONVapor", dependencies: [
            .product(name: "JSON", package: "Swift-JSON"),
            .product(name: "JSONSchema", package: "Swift-JSON"),
            .product(name: "JSONStreaming", package: "Swift-JSON"),
            .product(name: "Vapor", package: "vapor"),
        ]),
        .testTarget(name: "JSONVaporTests", dependencies: [
            "JSONVapor",
            .product(name: "JSON", package: "Swift-JSON"),
            .product(name: "JSONSchema", package: "Swift-JSON"),
            .product(name: "Vapor", package: "vapor"),
            .product(name: "VaporTesting", package: "vapor"),
        ]),
    ],
    swiftLanguageModes: [.v6]
)
