# Native HTTP and resource qualification contract

Execute after genuine root resolution. These are V0.5 requirements, not V0 passes.

The direct path is Data to exact JSON to exact writer to HTTP. Prove large integers/decimals and scalar-distinct keys survive semantically without Foundation generic JSON or [String: Any]. Normalized number spelling is allowed unless explicitly promised otherwise. Typed Codable is a separate projection: test integer range, Float/Double policy, key collisions, date/data strategies, default and per-call userInfo precedence and concurrent independence.

## Resource stages

| Stage | Current policy boundary | Witness |
|---|---|---|
| Transport body | Vapor route collection and Request.Body.collect | Real size/framing and collection failures |
| Parsing | JSONParsingOptions | Byte/work budget, strict syntax/UTF-8/document |
| Model conversion | JSONCodingOptions | Representability, callback/userInfo, limits, atomicity |
| Schema source parse | Current convenience initializer uses default JSONParser | Test/document default separately from schema options |
| Schema admission | Current convenience uses JSONSchemaDocument default limits | Explicit stage and boundary test |
| Schema compilation | Requested JSONSchemaOptions | Finite work, required vocabulary/ref failures, offline behavior |
| Schema evaluation | Plan plus requested options | Semantic false versus operational throw, independent state |
| Writing | JSONWritingOptions | Output/work failure before successful publication |

These are separate meters, not a cumulative CPU/RSS/wall-clock guarantee. Test small budgets at each configurable stage. Document source-initializer defaults or make a small native-evidence-backed fix where a promised limit is bypassed.

## Host status and disclosure

| Failure | Behavior to qualify |
|---|---|
| Malformed JSON | Fixed bounded 400 |
| Client body/input budget | Intentional fixed 413 |
| Completed schema rejection | Fixed 422 without schema/input details |
| Schema operational failure | Explicit server policy; never semantic invalidity |
| Output/configuration/model failure | Explicit host policy; no blanket resource-to-413 mapping |
| Cancellation | No successful publication; disconnected client may receive no response |
| Transport failure | Distinct transport classification and host policy |

Library failures propagate; the host owns public bodies and logging. Fixed Abort text does not establish safe middleware logs. Use secret sentinels in invalid input, schema metadata, headers and userInfo; assert absence from public bytes and captured host logs. Do not log raw rejected bodies to debug assertions.

Run both VaporTesting and live localhost TCP: health/exact, real POST echo/validated, valid and malformed/invalid/overlimit cases, operational schema and output failures. Check expected bytes/semantics, Content-Type and correct Content-Length when present; permit valid alternate framing without conflicting lengths. Test known and unknown-length/chunked or equivalent streamed admission.

Require 16 simultaneous successful requests with distinct exact values/sentinels plus independent failure, checking each result and logs. Verify .json registration preserves .jsonAPI, another content type and an independently configured application's defaults. Failed encoding must leave sentinel body and all headers unchanged. Establish successful nonempty-body behavior from Vapor's actual contract.

Cancellation needs before-entry and meaningful-owned-work witnesses using deterministic engine-supported checkpoints where available; a pre-cancelled no-work task is insufficient alone. Share immutable codecs/plans. No unchecked Sendable, hidden mutable globals, blanket catch-to-client-error, assertion weakening or private protocol shims.
