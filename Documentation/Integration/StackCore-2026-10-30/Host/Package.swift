// swift-tools-version: 6.4
import PackageDescription
let package = Package(name: "StackHost", platforms: [.macOS("27.0")], dependencies: [
 .package(path: "/Users/thorfuchs/Projects/Swift-JSON-Vapor/.qualification/ServerStack-2026-10-29/Snapshots/Swift-JSON-Vapor"),
 .package(path: "/Users/thorfuchs/Projects/Swift-JSON-Vapor/.qualification/ServerStack-2026-10-29/Snapshots/Swift-Liquid-Vapor"),
 .package(name: "Swift-Content-Collections", path: "/Users/thorfuchs/Projects/Swift-JSON-Vapor/.qualification/StackBaseline-2026-10-30/ContentCandidate"),
 .package(url: "https://github.com/vapor/vapor.git", exact: "5.0.0-beta.4"),
 .package(url: "https://github.com/ThorFuchs/Swift-JSON.git", exact: "1.7.0")
], targets: [.executableTarget(name: "StackHost", dependencies: [
 .product(name: "JSONVapor", package: "Swift-JSON-Vapor"), .product(name: "LiquidVapor", package: "Swift-Liquid-Vapor"),
 .product(name: "ContentCollectionsCore", package: "Swift-Content-Collections"),
 .product(name: "JSON", package: "Swift-JSON"), .product(name: "Vapor", package: "vapor")
]), .testTarget(name: "ContentCorePortableChecks", dependencies: [
 .product(name: "JSON", package: "Swift-JSON"),
 .product(name: "ContentCollectionsCore", package: "Swift-Content-Collections")
])], swiftLanguageModes: [.v6])
