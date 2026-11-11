import Foundation
import JSONVapor
import LiquidVapor
import ContentCollectionsCore
import Vapor

struct HostView: Encodable, Sendable { let name: String }
struct HostPayload: Content { let name: String; let count: Int }
enum BarrierFailure: Error { case timedOut }
actor RequestBarrier {
 private var arrivals = 0
 func wait() async throws {
  arrivals += 1
  let deadline = ContinuousClock.now.advanced(by: .seconds(20))
  while arrivals < 17 {
   if ContinuousClock.now >= deadline { throw BarrierFailure.timedOut }
   try await Task.sleep(for: .milliseconds(5))
  }
 }
 func count() -> Int { arrivals }
}
@main struct StackHost {
 static func main() async throws {
  let port = Int(ProcessInfo.processInfo.environment["JSONVAPOR_PORT"] ?? "8080") ?? 8080
  var content = ContentConfiguration.default(); content.useJSONVapor()
  let templates = try LiquidVaporTemplates([.init("hello", "<p>Hello {{ name | escape }}!</p>")])
  let renderer = LiquidVaporRenderer(templates: templates)
  let app = try Application(configuration: .init(address: .hostname("127.0.0.1", port: port)), services: .init(contentConfiguration: content, viewRenderer: .provided(renderer)))
  if let certificate = ProcessInfo.processInfo.environment["STACK_TLS_CERT"], let key = ProcessInfo.processInfo.environment["STACK_TLS_KEY"] {
   app.serverConfiguration.tlsConfiguration = .pemFile(certificateChainPath: certificate, privateKeyPath: key)
  }
  try configureDemoHost(app)
  let barrier = RequestBarrier()
  let schema = try JSONVaporSchema(source: #"{"type":"object","properties":{"count":{"type":"integer"}},"required":["count"]}"#)
  app.post("overlap", "json") { req async throws -> JSONVaporResponse in
   try await barrier.wait(); return JSONVaporResponse(try await demoParse(req))
  }
  app.get("overlap", "html", ":name") { req async throws -> View in
   try await barrier.wait(); return try await app.viewRenderer.for(req).render("hello", HostView(name: req.parameters.get("name") ?? "missing"))
  }
  app.post("overlap", "failure") { req async throws -> JSONVaporResponse in
   try await barrier.wait(); let value = try await demoParse(req); try schema.requireValid(value); return JSONVaporResponse(value)
  }
  app.get("overlap", "arrivals") { _ async -> String in String(await barrier.count()) }
  app.get("html", ":name") { req async throws -> View in
   try await app.viewRenderer.for(req).render("hello", HostView(name: req.parameters.get("name") ?? "missing"))
  }
  app.post("typed") { req async throws -> HostPayload in try await req.content.decode(HostPayload.self) }
  try await app.run()
 }
}
