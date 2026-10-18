// SPDX-License-Identifier: Apache-2.0
import Foundation
import JSONVapor
import Vapor

@main
struct VaporJSONExample {
    static func main() async throws {
        let port = Int(ProcessInfo.processInfo.environment["JSONVAPOR_PORT"] ?? "8080") ?? 8080
        var content = ContentConfiguration.default()
        content.useJSONVapor()
        let app = try Application(configuration:.init(address:.hostname("127.0.0.1",port:port)), services:.init(contentConfiguration:content))
        try configureDemoHost(app)
        try await app.run()
    }
}
