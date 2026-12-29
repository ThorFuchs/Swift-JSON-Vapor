// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

let package = Package(
    name: "Swift-JSON-Vapor",
    // Vapor 5 requires macOS 27; Linux is the primary platform.
    platforms: [.macOS(.v27)],
    products: [
        .library(name: "JSONVapor", targets: ["JSONVapor"]),
    ],
    dependencies: [
        .package(url: "https://github.com/ThorFuchs/Swift-JSON.git", from: "2.1.0"),
        // The adapter needs none of Vapor's optional traits. Applications keep
        // Vapor's default traits through their own Vapor dependency.
        .package(url: "https://github.com/vapor/vapor.git", from: "5.0.0-beta.6", traits: []),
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
