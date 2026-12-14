# Resources and cancellation

Know which component limits each stage of a request.

| Stage | Limited by |
|---|---|
| Body collection | Vapor's body and transport limits |
| Exact parsing | The codec's `JSONParsingOptions` |
| Model conversion | The requested type and `JSONCodingOptions` |
| Writing | The codec's `JSONWritingOptions` |
| Schema compilation and evaluation | `JSONSchemaOptions`, with a separate meter per operation |

These limits are finite by default, but they are logical limits, not one combined CPU, memory or wall-time budget. They do not replace authentication, rate limiting, transport timeouts or monitoring.

## Cancellation

`parseExactJSON` checks for cancellation before and after collecting the body. ``JSONVaporResponse`` checks before and after serialization. The content coder finishes serialization and checks cancellation before it changes the response body and headers. Swift-JSON's operations check for cancellation as they progress; the adapter does not add its own deadline.

A cancelled request never produces a successful JSON response. Vapor answers it with its own fallback, which depends on the transport.
