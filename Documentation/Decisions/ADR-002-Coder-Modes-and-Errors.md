# ADR-002 — Keep exact and typed modes separate

**Status:** accepted v0.1 design; native qualification pending.

Exact JSON is represented by Swift-JSON's `JSON` and HTTP `JSONVaporResponse`, not by `Any`, `Double` or Foundation's generic object representation. Typed Codable uses `JSONValueDecoder` and `JSONValueEncoder` with explicit configured strategies; model domains may be narrower. NewCodable is experimental and not a production API dependency.

Preserve cancellation, finite quotas and schema false/error distinction. The integration code does not return a generalized `JSONVaporError(status:)` because status and redacted body are host policies. The demo demonstrates a **sample** policy with error-classification tests; a production adaptor should add a reviewed error-mapping policy rather than catch every error.

`JSONVaporContentCoder` replaces only `.json`; it must not mutate `.jsonAPI` by accident or override unrelated installed Vapor coders. Vapor's `userInfo` is forwarded to the native Codable bridge. Once a composed single-invocation quota is proposed, it is a versioned API decision, not an undocumented global counter.
