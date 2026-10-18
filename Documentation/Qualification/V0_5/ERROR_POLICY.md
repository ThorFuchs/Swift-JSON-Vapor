# Native error and resource contract

The adapter propagates typed failures. Status codes and log disclosure are application policy. The demo and test hosts use explicit switches and fixed bounded JSON error bodies; their fallback for unknown operational errors is an explicitly logged server category, never a client syntax/schema verdict. They do not log error descriptions, rejected documents, schema details, authorization, User-Agent or userInfo values.

| Stage / failure | Demo policy | Executed witness |
|---|---|---|
| Strict parser syntax / UTF-8 / duplicate decoded key / second document | 400 `syntax` | Native exact tests, in-memory POST, real TCP POST |
| Client parser input budget | 413 `input-budget` | Parser limit 8 bytes, actual POST |
| Vapor body collection budget | 413 `transport-budget`, close | 20,002 bytes against 16 KiB, known Content-Length and chunked bodies |
| Completed schema rejection | 422 `schema-invalid` | Valid product succeeds; invalid price fails, independent concurrent failure |
| Nonproductive schema reference | 500 `schema-operation` | Public compiled self-reference, native and HTTP |
| Schema evaluation quota | 500 `json-operation` | 4,097-byte string against a 4,096-byte schema evaluation limit |
| Writer/output or invalid options | 500 `json-operation` | Output ceiling 1 byte and invalid cancellation quantum |
| Model representability / encoding callback | 500 `model-operation` | Infinity; encoding error containing a userInfo secret |
| Body read / transport failure | Distinct `transport` host category; connection may be gone | Real incomplete Content-Length plus TCP half-close: zero response bytes, terminal EOF, no success |
| Cancellation | Host intent 503 `cancelled`; transport may abort | In-memory policy; real before-entry and after 512 native encode calls both yielded empty 500, Content-Length 0, Connection close |
| Unknown operational error | 500 `unexpected-operation` with fixed log category | Explicit policy in source; no synthetic unknown-error pass claimed |

The first TCP attempt expected a delivered 503 and failed. The retained pinned `NIOHTTPServer+AbortRequest.swift` explains its actual HTTP/1.1 empty-500 fallback when a handler throws before a response starts. The revised witness checks exactly that empty body, zero length and connection-close shape, or a delivered host 503 / terminal disconnect. It never accepts a successful response, a timeout, or arbitrary error payload. Both successful live runs are retained, including the final stronger transport/cancellation category assertions. HTTP/2/3 behavior was not executed. The peer half-close test is transport-admission evidence; it does not establish general disconnect cancellation semantics.

BODY, HEADER, SCHEMA and USERINFO secret sentinels were absent from public failure bytes and the complete captured successful-run server logs. In-memory tests independently captured application logs, including error/metadata fields. A fixed Abort reason alone was not treated as sufficient proof.

Resource stages have separate finite meters: Vapor collection; JSON parser; typed encoder/decoder; schema source parse; schema document admission; compilation; evaluation; writer. Tests exercise a small limit at each configurable stage. `JSONVaporSchema(source:options:)` parses with default balanced parser options and admits with default balanced document limits; its `options` govern compilation/evaluation only. The public `document:` initializer supports a separately prepared document with explicit admission limits. The deep-source test proves these boundaries. No cumulative CPU/RSS/wall-clock guarantee is claimed.

Exact paths never use a Double intermediary, Foundation generic JSON or String-key dictionaries. Numeric spelling may normalize, including -0 to mathematical zero. Codable is a declared model projection: native tests cover integer bounds/overflow, finite Float/Double rounding, nonfinite rejection, Unicode scalar-key collisions, date/data strategies and per-call userInfo precedence. Failed or cancelled typed encoding preserves the original body and every header; successful nonempty-body encoding appends, matching the actual pinned Vapor JSONEncoder contract.
