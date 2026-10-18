// swift-tools-version: 6.4
import PackageDescription
let package = Package(
    name: "TSanCollectionsReproducer",
    platforms: [.macOS("27.0")],
    products: [.library(name: "Probe", targets: ["Probe"])],
    dependencies: [.package(url: "https://github.com/apple/swift-collections", exact: "1.6.0", traits: ["UnstableContainersPreview"])],
    targets: [.target(name: "Probe", dependencies: [.product(name: "BasicContainers", package: "swift-collections")])],
    swiftLanguageModes: [.v6]
)
