// swift-tools-version: 6.4
import PackageDescription

let package = Package(
    name: "Combined",
    platforms: [.macOS("27.0")],
    dependencies: [
        .package(url: "https://github.com/ThorFuchs/Swift-JSON.git", exact: "1.5.1"),
        .package(url: "https://github.com/vapor/vapor.git", exact: "5.0.0-beta.4")
    ],
    targets: [],
    swiftLanguageModes: [.v6]
)
