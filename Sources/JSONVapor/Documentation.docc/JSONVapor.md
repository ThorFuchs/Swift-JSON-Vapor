# ``JSONVapor``

Integrate exact JSON values, explicit native Codable conversion and reusable offline schemas with Vapor 5.

## Overview

Choose the exact path when decimal mathematics and decoded Unicode scalar member identity matter. Choose the typed content coder when the requested Swift model intentionally narrows that domain. Registration is opt-in and configured before application construction; the library does not replace Vapor's defaults automatically.

This source catalog belongs to an unapproved RC1 engineering preview. The accepted dependency baseline is Swift-JSON 1.7.0 with Vapor 5.0.0-beta.4 and macOS 27. Qualification is bound to actual source/tool/command receipts; catalog presence alone proves neither native compilation, public-example execution nor hosted-site acceptance. Mac ordinary results do not establish sanitizer or native Linux support.

The host owns transport admission, status codes, authentication and confidential logging. Parsing, writing, coding and schema operations have separate finite limits; the adapter makes no combined CPU/RSS/time guarantee.

## Topics

### Exact values and HTTP

- ``JSONVaporCodec``
- ``JSONVaporResponse``
- <doc:ExactJSONAndHTTP>

### Typed content and context

- ``JSONVaporContentCoder``
- <doc:TypedContentAndContext>

### Offline validation

- ``JSONVaporSchema``
- ``JSONVaporSchemaError``
- <doc:OfflineSchemaAndFailures>

### Resource ownership and terminality

- <doc:ResourcesAndCancellation>
