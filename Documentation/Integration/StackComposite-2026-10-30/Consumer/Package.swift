// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "FullStack", platforms: [.macOS("27.0")], dependencies: [
        .package(path: "/Users/thorfuchs/Projects/Swift-JSON-Vapor/.qualification/ServerStack-2026-10-29/Snapshots/Swift-JSON-Vapor"),
        .package(path: "/Users/thorfuchs/Projects/Swift-JSON-Vapor/.qualification/ServerStack-2026-10-29/Snapshots/Swift-Liquid-Vapor"),
        .package(name: "Swift-Content-Collections", path: "/Users/thorfuchs/Projects/Swift-JSON-Vapor/.qualification/StackBaseline-2026-10-30/ContentCandidate")
    ], targets: [.executableTarget(name: "Probe", dependencies: [
            .product(name: "JSONVapor", package: "Swift-JSON-Vapor"),
            .product(name: "LiquidVapor", package: "Swift-Liquid-Vapor"),
            .product(name: "ContentCollectionsCore", package: "Swift-Content-Collections")
        ])], swiftLanguageModes: [.v6])
