// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

let package = Package(
    name: "JSONVaporExample",
    platforms: [.macOS(.v27)],
    dependencies: [
        .package(path: "../.."),
        .package(url: "https://github.com/vapor/vapor.git", from: "5.0.0-beta.6"),
        .package(url: "https://github.com/ThorFuchs/Swift-JSON.git", from: "2.0.0"),
    ],
    targets: [
        .executableTarget(name: "VaporJSONExample", dependencies: [
            .product(name: "JSONVapor", package: "Swift-JSON-Vapor"),
            .product(name: "JSON", package: "Swift-JSON"),
            .product(name: "Vapor", package: "vapor"),
        ]),
        // The program under "Get started" on the documentation website.
        .executableTarget(name: "QuickStart", dependencies: [
            .product(name: "JSONVapor", package: "Swift-JSON-Vapor"),
            .product(name: "Vapor", package: "vapor"),
        ]),
    ],
    swiftLanguageModes: [.v6]
)
