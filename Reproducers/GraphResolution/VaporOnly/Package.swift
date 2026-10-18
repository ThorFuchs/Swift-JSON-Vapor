// swift-tools-version: 6.4
import PackageDescription

let package = Package(
    name: "VaporOnly",
    platforms: [.macOS("27.0")],
    dependencies: [
        .package(url: "https://github.com/vapor/vapor.git", exact: "5.0.0-beta.4")
    ],
    targets: [],
    swiftLanguageModes: [.v6]
)
