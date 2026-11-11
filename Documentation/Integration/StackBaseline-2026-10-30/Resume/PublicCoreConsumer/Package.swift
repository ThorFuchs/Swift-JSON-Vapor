// swift-tools-version: 6.4
import PackageDescription
import Foundation
let root = "/Users/thorfuchs/Projects/Swift-JSON-Vapor/.qualification/StackBaseline-2026-10-30/ContentCandidate"
let package = Package(name: "PublicCoreConsumer", platforms: [.macOS("27.0"), .iOS("27.0")], products: [.executable(name: "PublicCoreConsumer", targets: ["PublicCoreConsumer"])], dependencies: [.package(url: "https://github.com/ThorFuchs/Swift-JSON.git", revision: "8557badef562cf2f059e964c113d4a7f60ecbe6c"), .package(name: "Swift-Content-Collections", path: root)], targets: [.executableTarget(name: "PublicCoreConsumer", dependencies: [.product(name: "JSON", package: "Swift-JSON"), .product(name: "ContentCollectionsCore", package: "Swift-Content-Collections")])], swiftLanguageModes: [.v6])
