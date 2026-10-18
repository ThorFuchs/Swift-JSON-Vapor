// swift-tools-version: 6.4
// SPDX-License-Identifier: Apache-2.0
import PackageDescription

let package = Package(
    name: "JSONVaporExample",
    platforms: [.macOS("27.0")],
    dependencies: [
        .package(path: "../.."),
        .package(url: "https://github.com/vapor/vapor.git", exact: "5.0.0-beta.4"),
        .package(url: "https://github.com/ThorFuchs/Swift-JSON.git", exact: "1.5.1"),
    ],
    targets: [
        .executableTarget(name: "VaporJSONExample", dependencies: [
            .product(name: "JSONVapor", package: "Swift-JSON-Vapor"),
            .product(name: "JSON", package: "Swift-JSON"),
            .product(name: "Vapor", package: "vapor"),
        ]),
    ],
    swiftLanguageModes: [.v6]
)
