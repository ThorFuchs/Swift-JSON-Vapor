// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import JSON
import JSONSchema
import JSONVapor
import Logging
import Synchronization
import Testing
import Vapor
import VaporTesting

final class CapturedHostLogs: Sendable {
    let entries = Mutex<[String]>([])
    var text: String { entries.withLock { $0.joined(separator:"\n") } }
    var logger: Logger { Logger(label:"JSONVaporWitness") { _ in CaptureHandler(sink:self) } }
}
struct CaptureHandler: LogHandler {
    let sink: CapturedHostLogs
    var logLevel: Logger.Level = .trace
    var metadata: Logger.Metadata = [:]
    var metadataProvider: Logger.MetadataProvider?
    subscript(metadataKey key: String) -> Logger.Metadata.Value? {
        get { metadata[key] }
        set { metadata[key] = newValue }
    }
    func log(event: LogEvent) {
        let text = "\(event.level) \(event.message) \(event.metadata ?? [:]) \(String(describing:event.error)) \(metadata)"
        sink.entries.withLock { $0.append(text) }
    }
}

enum WitnessClientFailure: Error { case syntax, inputBudget }

/// This is a host-owned policy; adapters continue throwing their original errors.
/// Unknown operational errors receive an explicitly logged server failure, never a client verdict.
func witnessErrorResponse(_ error: any Error) -> Response {
    let status: HTTPResponse.Status
    let category: String
    switch error {
    case WitnessClientFailure.syntax: (status,category) = (.badRequest,"syntax")
    case WitnessClientFailure.inputBudget: (status,category) = (.contentTooLarge,"input-budget")
    case JSONVaporSchemaError.invalid: (status,category) = (.unprocessableContent,"schema-invalid")
    case is JSONSchemaCompilationFailure, is JSONSchemaEvaluationFailure: (status,category) = (.internalServerError,"schema-operation")
    case let failure as JSONFailure where failure.isCancellation: (status,category) = (.serviceUnavailable,"cancelled")
    case is JSONFailure: (status,category) = (.internalServerError,"json-operation")
    case is EncodingError, is DecodingError: (status,category) = (.internalServerError,"model-operation")
    case is CancellationError: (status,category) = (.serviceUnavailable,"cancelled")
    case is RequestBodyTransportFailed, is RequestBodyReadFailed: (status,category) = (.internalServerError,"transport")
    case let abort as any AbortError where abort.status == .contentTooLarge: (status,category) = (.contentTooLarge,"transport-budget")
    default: (status,category) = (.internalServerError,"unexpected-operation")
    }
    Logger.current.warning("JSON host failure", metadata:["category":.string(category)])
    var response = Response(status:status, body:.init(string:"{\"error\":\"\(category)\"}"))
    response.headers.contentType = .json
    if status == .contentTooLarge { response.headers[.connection] = "close" }
    return response
}

func witnessParse(_ request: Request, codec: JSONVaporCodec = .init()) async throws -> JSON {
    do { return try await request.parseExactJSON(using:codec) }
    catch let error as JSONVaporRequestError where error.failure.category == .syntax { throw WitnessClientFailure.syntax }
    catch let error as JSONVaporRequestError where error.failure.category == .resource { throw WitnessClientFailure.inputBudget }
}

func configureWitnessHost(_ app: Application) throws {
    let codec = JSONVaporCodec()
    let schema = try JSONVaporSchema(source:#"{"type":"object","properties":{"count":{"type":"integer"}},"required":["count"],"additionalProperties":false,"description":"SCHEMA-SENTINEL"}"#)
    let operational = try JSONVaporSchema(source:##"{"$ref":"#","description":"SCHEMA-SENTINEL"}"##)
    app.middleware = .init()
    app.middleware.use(ErrorMiddleware { _, error in witnessErrorResponse(error) })
    app.get("exact") { _ async throws in JSONVaporResponse(try codec.parse(Data(#"{"n":9007199254740993,"fraction":0.1}"#.utf8))) }
    app.post("echo") { req async throws in JSONVaporResponse(try await witnessParse(req)) }
    app.post("validated") { req async throws in
        let value = try await witnessParse(req); try schema.requireValid(value); return JSONVaporResponse(value)
    }
    app.post("operational") { req async throws in
        let value = try await witnessParse(req); try operational.requireValid(value); return JSONVaporResponse(value)
    }
    var inputLimits = JSONLimits.balanced; inputLimits[.inputBytes] = 8
    let inputCodec = JSONVaporCodec(parsing:.init(limits:inputLimits))
    app.post("input-budget") { req async throws in JSONVaporResponse(try await witnessParse(req,codec:inputCodec)) }
    var outputLimits = JSONLimits.balanced; outputLimits[.outputBytes] = 1
    let outputCodec = JSONVaporCodec(writing:.init(limits:outputLimits))
    app.get("output-budget") { _ async throws in JSONVaporResponse(.boolean(true),codec:outputCodec) }
    app.get("cancel") { req async throws in
        withUnsafeCurrentTask { $0?.cancel() }
        return JSONVaporResponse(try await req.parseExactJSON())
    }
}

func witnessPost(_ client: any TestClient, path: URI, bytes: Data) async throws -> ClientResponse {
    try await client.post(path, headers:[.authorization:"HEADER-SENTINEL", .userAgent:"HEADER-SENTINEL"]) {
        $0.body = .init(data:bytes); $0.headers.contentType = .json
    }
}

@Suite("Host error policy over in-memory HTTP")
struct JSONVaporHTTPWitnessTests {
    @Test("actual exact GET and echo/validated POST")
    func actualPosts() async throws {
        try await withApp(configure:{ try configureWitnessHost($0) }) { app in
            try await app.testing { client in
                let exact = try await client.get("/exact")
                #expect(exact.status == .ok); #expect(exact.headers.contentType == .json)
                let bytes = Data("{\"n\":9007199254740993,\"precise\":0.1,\"é\":1,\"e\u{301}\":2}".utf8)
                let response = try await witnessPost(client,path:"/echo",bytes:bytes)
                let text = try await response.body.requireString()
                #expect(response.status == .ok); #expect(response.headers.contentType == .json)
                #expect(try JSONVaporCodec().parse(Data(text.utf8)) == JSONVaporCodec().parse(bytes))
                if let length = response.headers[.contentLength] { #expect(Int(length) == text.utf8.count) }
                let valid = try await witnessPost(client,path:"/validated",bytes:Data(#"{"count":9007199254740993}"#.utf8))
                #expect(valid.status == .ok); _ = try await valid.body.requireString()
            }
        }
    }

    @Test("safe client errors and explicit operational failures")
    func confidentialFailures() async throws {
        let logs = CapturedHostLogs()
        try await withApp(logger:logs.logger,configure:{ try configureWitnessHost($0) }) { app in
            try await app.testing { client in
                let cases: [(URI,Data,HTTPResponse.Status)] = [
                    ("/echo",Data(#"{"secret":"BODY-SENTINEL"} trailing"#.utf8),.badRequest),
                    ("/validated",Data(#"{"count":"BODY-SENTINEL"}"#.utf8),.unprocessableContent),
                    ("/input-budget",Data(#"{"secret":"BODY-SENTINEL"}"#.utf8),.contentTooLarge),
                    ("/operational",Data("null".utf8),.internalServerError)
                ]
                for (path,bytes,status) in cases {
                    let response = try await witnessPost(client,path:path,bytes:bytes)
                    let text = try await response.body.requireString()
                    #expect(response.status == status); #expect(text.utf8.count < 128)
                    let safe = !["BODY-SENTINEL","HEADER-SENTINEL","SCHEMA-SENTINEL"].contains { text.contains($0) }
                    #expect(safe)
                }
                let output = try await client.get("/output-budget")
                #expect(output.status == .internalServerError); _ = try await output.body.requireString()
            }
        }
        let safeLogs = !["BODY-SENTINEL","HEADER-SENTINEL","SCHEMA-SENTINEL"].contains { logs.text.contains($0) }
        #expect(safeLogs); #expect(logs.text.contains("schema-operation")); #expect(logs.text.contains("json-operation"))
    }

    @Test("sixteen successes with independent schema failure")
    func simultaneousRequests() async throws {
        let logs = CapturedHostLogs()
        try await withApp(logger:logs.logger,configure:{ try configureWitnessHost($0) }) { app in
            try await app.testing { client in
                try await withThrowingTaskGroup(of:Void.self) { group in
                    for i in 0..<16 {
                        group.addTask {
                            let input = Data("{\"n\":\(9007199254740993+i),\"owner\":\"request-\(i)\"}".utf8)
                            let response = try await witnessPost(client,path:"/echo",bytes:input)
                            let text = try await response.body.requireString()
                            #expect(response.status == .ok); #expect(response.headers[.authorization] == nil)
                            #expect(try JSONVaporCodec().parse(Data(text.utf8)) == JSONVaporCodec().parse(input))
                        }
                    }
                    group.addTask {
                        let bad = try await witnessPost(client,path:"/validated",bytes:Data(#"{"count":"BODY-SENTINEL"}"#.utf8))
                        #expect(bad.status == .unprocessableContent); _ = try await bad.body.requireString()
                    }
                    try await group.waitForAll()
                }
            }
        }
        let safe = !logs.text.contains("SENTINEL"); #expect(safe)
    }

    @Test("in-memory cancelled request cannot succeed")
    func cancelledRequest() async throws {
        try await withApp(configure:{ try configureWitnessHost($0) }) { app in
            try await app.testing { client in
                let terminated = try await Task {
                    do {
                        let response = try await client.get("/cancel")
                        _ = try await response.body.requireString()
                        return response.status == .serviceUnavailable
                    } catch is CancellationError { return true }
                }.value
                #expect(terminated)
                let next = try await client.get("/exact")
                #expect(next.status == .ok); _ = try await next.body.requireString()
            }
        }
    }
}
