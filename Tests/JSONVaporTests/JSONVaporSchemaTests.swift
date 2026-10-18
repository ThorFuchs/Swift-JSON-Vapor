// SPDX-License-Identifier: Apache-2.0
import JSON
import Testing
@testable import JSONVapor

@Suite("Offline JSON Schema admission")
struct JSONVaporSchemaTests {
    private let source = #"{"type":"object","properties":{"count":{"type":"integer","minimum":0}},"required":["count"],"additionalProperties":false}"#

    @Test func validatesExactDocument() throws {
        let schema = try JSONVaporSchema(source: source)
        let value = try JSONParser().parse(#"{"count":9007199254740993}"#)
        #expect(try schema.validate(value).isValid)
        try schema.requireValid(value)
    }

    @Test func invalidDoesNotMasqueradeAsOperationalFailure() throws {
        let schema = try JSONVaporSchema(source: source)
        let bad = try JSONParser().parse(#"{"count":-1}"#)
        #expect(try !schema.validate(bad).isValid)
        #expect(throws: JSONVaporSchemaError.invalid) { try schema.requireValid(bad) }
    }
}
