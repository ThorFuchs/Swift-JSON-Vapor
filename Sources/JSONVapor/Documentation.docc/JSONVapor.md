# ``JSONVapor``

Integrate exact JSON values, explicit native Codable conversion and reusable offline schemas with Vapor 5.

## Overview

Choose the exact path when decimal mathematics and decoded Unicode scalar member identity matter. Choose the typed content coder when the requested Swift model intentionally narrows that domain. Registration is opt-in and configured before application construction; the library does not replace Vapor's defaults automatically.

JSONVapor supports Vapor 5 (currently in beta) with Swift-JSON 2.1.0 or later 2.x, on Linux and on macOS 27 or later.

A request body that Swift-JSON rejects reaches the client as a 4xx response, as with Vapor's default coder: see ``JSONVaporRequestError`` and ``JSONVaporSchemaError``. The host still owns authentication, logging and transport limits. Parsing, writing, coding and schema evaluation each have their own finite limits; they are not a combined CPU, memory or time guarantee.

## Topics

### Exact values and HTTP

- ``JSONVaporCodec``
- ``JSONVaporResponse``
- <doc:ExactJSONAndHTTP>

### Streamed records

- ``JSONVaporRecords``
- ``JSONVaporStreamResponse``
- ``JSONVaporRecordFormat``
- <doc:StreamingRecords>

### Typed content and context

- ``JSONVaporContentCoder``
- <doc:TypedContentAndContext>

### Offline validation

- ``JSONVaporSchema``
- ``JSONVaporSchemaMiddleware``
- ``JSONVaporSchemaError``
- ``JSONVaporRequestError``
- <doc:OfflineSchemaAndFailures>

### Limits and cancellation

- <doc:ResourcesAndCancellation>
