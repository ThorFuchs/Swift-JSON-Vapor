// SPDX-License-Identifier: Apache-2.0
import Foundation
import HTTPTypes
import JSON
import JSONSchema
import JSONVapor
import Logging
import Vapor

enum DemoClientFailure: Error { case syntax, inputBudget }

/// This is a host-owned policy; adapters continue throwing their original errors.
/// Unknown operational errors receive an explicitly logged server failure, never a client verdict.
func demoErrorResponse(_ error: any Error) -> Response {
    let status: HTTPResponse.Status
    let category: String
    switch error {
    case DemoClientFailure.syntax: (status,category) = (.badRequest,"syntax")
    case DemoClientFailure.inputBudget: (status,category) = (.contentTooLarge,"input-budget")
    case JSONVaporSchemaError.invalid: (status,category) = (.unprocessableContent,"schema-invalid")
    case is JSONSchemaCompilationFailure, is JSONSchemaEvaluationFailure: (status,category) = (.internalServerError,"schema-operation")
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

func demoParse(_ request: Request, codec: JSONVaporCodec = .init()) async throws -> JSON {
    do { return try await request.parseExactJSON(using:codec) }
    catch let failure as JSONFailure where failure.category == .syntax { throw DemoClientFailure.syntax }
    catch let failure as JSONFailure where failure.category == .resource { throw DemoClientFailure.inputBudget }
}

struct DemoContext: Encodable {
    static let key = CodingUserInfoKey(rawValue:"demo.context")!
    func encode(to encoder: any Encoder) throws {
        var container = encoder.singleValueContainer()
        try container.encode(encoder.userInfo[Self.key] as? String ?? "missing")
    }
}
struct DemoContextFailure: Encodable {
    func encode(to encoder: any Encoder) throws {
        let context = encoder.userInfo[DemoContext.key] as? String ?? "missing"
        throw EncodingError.invalidValue(context, .init(codingPath:encoder.codingPath, debugDescription:context))
    }
}
struct DemoCancelAfterWork: Encodable {
    func encode(to encoder: any Encoder) throws {
        var container = encoder.unkeyedContainer()
        for i in 0..<512 { try container.encode(i) }
        Logger.current.info("Cancellation checkpoint",metadata:["completed":"512"])
        withUnsafeCurrentTask { $0?.cancel() }
        try container.encode(512)
    }
}

func configureDemoHost(_ app: Application) throws {
    let codec = JSONVaporCodec()
    let schema = try JSONVaporSchema(source:#"{"type":"object","properties":{"name":{"type":"string"},"price":{"type":"number","minimum":0}},"required":["name","price"],"additionalProperties":false,"description":"SCHEMA-SENTINEL"}"#)
    let operational = try JSONVaporSchema(source:##"{"$ref":"#","description":"SCHEMA-SENTINEL"}"##)
    var schemaLimits = JSONLimits.balanced; schemaLimits[.stringBytes] = 4096
    let resourceSchema = try JSONVaporSchema(source:"true",options:.init(limits:schemaLimits))
    app.routes.defaultMaxBodySize = "16kb"
    app.middleware = .init()
    app.middleware.use(ErrorMiddleware { _, error in demoErrorResponse(error) })
    app.get("health") { _ in "ok" }
    app.get("exact") { _ async throws in
        JSONVaporResponse(try codec.parse(Data(#"{"large":9007199254740993,"precise":0.1,"exponent":1e400,"zero":-0}"#.utf8)))
    }
    app.post("echo") { req async throws in JSONVaporResponse(try await demoParse(req)) }
    app.post("validated") { req async throws in
        let value = try await demoParse(req); try schema.requireValid(value); return JSONVaporResponse(value)
    }
    app.post("schema-operation") { req async throws in
        let value = try await demoParse(req); try operational.requireValid(value); return JSONVaporResponse(value)
    }
    app.post("schema-resource") { req async throws in
        let value = try await demoParse(req); try resourceSchema.requireValid(value); return JSONVaporResponse(value)
    }
    var inputLimits = JSONLimits.balanced; inputLimits[.inputBytes] = 8
    let inputCodec = JSONVaporCodec(parsing:.init(limits:inputLimits))
    app.post("input-budget") { req async throws in JSONVaporResponse(try await demoParse(req,codec:inputCodec)) }
    var outputLimits = JSONLimits.balanced; outputLimits[.outputBytes] = 1
    let outputCodec = JSONVaporCodec(writing:.init(limits:outputLimits))
    app.get("output-budget") { _ async throws in JSONVaporResponse(.boolean(true),codec:outputCodec) }
    app.get("model-failure") { _ async throws in
        JSONVaporResponse(try codec.parse(codec.encode(Double.infinity)))
    }
    var invalidLimits = JSONLimits.balanced; invalidLimits[.cancellationQuantum] = 0
    let invalidCodec = JSONVaporCodec(parsing:.init(limits:invalidLimits))
    app.get("config-failure") { _ async throws in JSONVaporResponse(try invalidCodec.parse(Data("42".utf8))) }
    app.get("context") { req async throws in
        let context = req.headers[HTTPField.Name("X-Context")!] ?? "default"
        let bytes = try codec.encode(DemoContext(),userInfo:[DemoContext.key:context])
        return JSONVaporResponse(try codec.parse(bytes))
    }
    app.get("context-failure") { _ async throws in
        JSONVaporResponse(try codec.parse(codec.encode(DemoContextFailure(),userInfo:[DemoContext.key:"USERINFO-SENTINEL"])))
    }
    app.get("cancel-before") { req async throws in
        withUnsafeCurrentTask { $0?.cancel() }
        return JSONVaporResponse(try await req.parseExactJSON())
    }
    app.get("cancel-work") { _ async throws in
        JSONVaporResponse(try codec.parse(codec.encode(DemoCancelAfterWork())))
    }
}
