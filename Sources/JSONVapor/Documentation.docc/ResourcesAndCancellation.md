# Resources and cancellation

Keep finite operation policy, transport admission and successful publication distinct.

| Stage | Owner and boundary |
|---|---|
| Body collection | Vapor and the application's transport/body policy |
| Exact parsing | Codec parser options and the native strict whole-document parser |
| Model conversion | The requested type and published coding limits/strategies |
| Writing | Writer options and complete buffer serialization |
| Schema preparation | Separate source parsing, document admission and compilation |
| Schema evaluation | Per-evaluation public schema options and invocation state |

These stages do not form one cumulative CPU, resident-memory or wall-time budget. Defaults are finite, but they do not replace authentication, rate limiting, bounded queues, transport timeouts or host monitoring. Logical operation accounting is not RSS.

## Cancellation and publication

The exact request extension checks cancellation around body collection. The exact response checks before and after serialization. The content coder finishes serialization and checks cancellation before changing the supplied body/headers. Underlying Swift-JSON operations implement their own progress checks; the adapter does not add a universal deadline.

Native in-memory and actual HTTP witnesses are distinct. In the pinned HTTP/1.1 demo, both before-entry and after-owned-work cancellation produced Vapor's empty 500/connection-close fallback. No successful JSON was published, and an independent health request recovered. A truncated body produced terminal closure with no response bytes. These observations do not establish HTTP/2/3 behavior or guarantee cancellation of all work on every client disconnect.

## Error classification and confidentiality

A completed schema false verdict, invalid syntax, client input budget, output/evaluation budget, model representability error, cancellation and transport failure remain separate categories. The host chooses bounded public responses and fixed/redacted logs. Operational failure must not masquerade as a completed schema rejection.

The reference server is an engineering qualification host with generated failure routes. It is not a production deployment template and makes no blanket denial-of-service or security claim. Sanitizer runtime, native Linux, clean automation and hosted documentation results require their own executed evidence; ordinary Mac tests do not supply them.
