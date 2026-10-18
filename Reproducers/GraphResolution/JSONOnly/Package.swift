// swift-tools-version: 6.4
import PackageDescription

let package = Package(
    name: "JSONOnly",
    platforms: [.macOS("27.0")],
    dependencies: [
        .package(url: "https://github.com/ThorFuchs/Swift-JSON.git", exact: "1.5.1")
    ],
    targets: [],
    swiftLanguageModes: [.v6]
)
