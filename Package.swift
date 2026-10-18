// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

// Swift-JSON 1.5.1 and Vapor 5.0.0-beta.4 are the explicitly qualified candidates
// for this bootstrap. Update pins only after recording a fresh compatibility gate.
let package = Package(
    name: "Swift-JSON-Vapor",
    platforms: [.macOS("27.0")],
    products: [
        .library(name: "JSONVapor", targets: ["JSONVapor"]),
    ],
    dependencies: [
        .package(url: "https://github.com/ThorFuchs/Swift-JSON.git", exact: "1.5.1"),
        .package(url: "https://github.com/vapor/vapor.git", exact: "5.0.0-beta.4"),
    ],
    targets: [
        .target(name: "JSONVapor", dependencies: [
            .product(name: "JSON", package: "Swift-JSON"),
            .product(name: "JSONSchema", package: "Swift-JSON"),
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
