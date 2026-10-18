# V1 observed HTTP and failure policy

The shipping adapter and demo policy are unchanged from accepted V0.5. The fresh V1 Mac demo passed all 60 witnesses through the portable explicit-binary harness. See LOGS/HTTP-MAC/HTTP_RECEIPTS.json, its complete server log and per-case JSONL; final binary/source discovery is separately verified. The full Debug and Release suites each executed 28 functions / 36 parameterized invocations.

| Failure | Actual policy / witness |
|---|---|
| Syntax, bad UTF-8, decoded duplicate key, second document, nonfinite token | 400, bounded `syntax` |
| Parser input budget / known-length and chunked 16 KiB body ceiling | 413 with separate `input-budget` / `transport-budget` category |
| Completed schema rejection | 422 `schema-invalid`; 16 simultaneous valid requests remain independent |
| Nonproductive schema operation | 500 `schema-operation` |
| Schema/writer/output/options quota or configuration | 500 `json-operation`, distinct from invalid input |
| Typed nonrepresentability / callback | 500 `model-operation` |
| Cancellation before entry / during owned encoding | Both actual pinned HTTP/1.1 responses: empty 500, Content-Length 0, Connection close; no JSON success. During-encode checkpoint is 512 elements |
| Truncated Content-Length with peer half-close | Terminal EOF, zero response bytes and separate `transport` server-log category |

Both cancellation categories and the transport category are asserted in captured logs. BODY, HEADER, SCHEMA and USERINFO secret sentinels are absent from all public failure bytes and the full successful-run server log. The harness does not accept arbitrary 5xx responses or timeouts as cancellation success. HTTP/2/3 and general disconnect cancellation semantics were not executed.

Direct paths retain exact decimal values and Unicode scalar-distinct keys. Codable remains an explicit model projection. Body/parser/model/schema/writer budgets are separate finite meters, not a measured cumulative CPU/RSS guarantee. Full body and schema admission precede success. No catch-all conversion to client 400/422 or disclosure of error descriptions was added.

The recorder's capacity status 125 is an engineering infrastructure stop before tests; it is not an HTTP error verdict, adapter defect or sanitizer pass. Complete failed output and source/tool/lock identities are retained. Ordinary native tests and TCP cannot substitute for instrumented execution.
