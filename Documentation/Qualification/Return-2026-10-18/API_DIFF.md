# Public API review — source inspection only

No shipping API or runtime/test implementation changed from the supplied import. A compiler-qualified ABI, overload and independent public-consumer audit is blocked by G0.

| Adapter use | Published pin evidence | Outcome |
|---|---|---|
| Exact parse/write | Swift-JSON `JSONParser.parse(Data)` and `JSONWriter.write(JSON) -> Data` | Public symbols present; not compiled as integration |
| Typed model conversion | `JSONValueEncoder`, `JSONValueDecoder`, mutable value `JSONCodingOptions.userInfo` | Public symbols present; projection semantics untested |
| Schema preparation/evaluation | `JSONSchemaDocument`, `JSONSchemaCompiler.compile`, `CompiledJSONSchema.validate(_:options:)` | Public symbols present in 1.5.1; no unreleased API imported |
| Content coding | Vapor `ContentEncoder`/`ContentDecoder`, `Data`, `HTTPFields`, Sendable userInfo signatures | Source signatures inspected; conformance not compiled |
| Opt-in configuration | `ContentConfiguration.use(encoder:for:)`, `.use(decoder:for:)` and service configuration | Source signatures inspected; registration isolation untested |
| Request/response | `Request.Body.collect(max:) -> Data?`, public `Response` | Source signatures inspected; transport, lifetime and response behavior untested |

`LOGS/upstream-api-sources.json` binds each retained source to the exact released commit and SHA-256. Public source availability alone does not prove that this starter source compiles or behaves correctly.

The root manifest still declares exactly two upstream packages and one shipping library, `JSONVapor`. YYJSON and NewCodable are absent from that manifest and the shipping adapter. Full transitive target reachability is unqualified until resolution succeeds; this report does not assert that Vapor's transitive graph contains no C targets.

Changes in this return are the baseline freeze, bounded evidence tooling, three graph reproducers and their genuine JSON-only lock, static source-count correction, return packaging and qualification documentation. The patch and exact Git state are in `SRC/` and `REPO_STATE.json`.
