// swift-tools-version: 6.4
import PackageDescription
let package = Package(
    name:"JSONVaporPublicConsumer", platforms:[.macOS("27.0")],
    dependencies:[
        .package(path:"/Users/thorfuchs/Projects/Swift-JSON-Vapor"),
        .package(url:"https://github.com/ThorFuchs/Swift-JSON.git",exact:"1.7.0"),
        .package(url:"https://github.com/vapor/vapor.git",exact:"5.0.0-beta.4")
    ],
    targets:[.executableTarget(name:"PublicConsumer",dependencies:[
        .product(name:"JSONVapor",package:"Swift-JSON-Vapor"),
        .product(name:"JSON",package:"Swift-JSON"),
        .product(name:"Vapor",package:"vapor")
    ])],swiftLanguageModes:[.v6]
)
