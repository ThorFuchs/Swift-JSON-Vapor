// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "Adapters", platforms: [.macOS("27.0")], dependencies: [
        .package(path: "/Users/thorfuchs/Projects/Swift-JSON-Vapor/.qualification/ServerStack-2026-10-29/Snapshots/Swift-JSON-Vapor"),
        .package(path: "/Users/thorfuchs/Projects/Swift-JSON-Vapor/.qualification/ServerStack-2026-10-29/Snapshots/Swift-Liquid-Vapor")
    ], targets: [.executableTarget(name: "Probe", dependencies: [
            .product(name: "JSONVapor", package: "Swift-JSON-Vapor"),
            .product(name: "LiquidVapor", package: "Swift-Liquid-Vapor")
        ])], swiftLanguageModes: [.v6])
