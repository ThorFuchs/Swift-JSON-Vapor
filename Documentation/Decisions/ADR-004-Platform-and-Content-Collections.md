# ADR-004 — Preserve portable data and keep collections independent

**Status:** proposed boundary for next strategy track; not implemented.

The Swift-JSON exact data engine is portable to separately qualified Linux and WASI hosts. The JSONVapor adapter is a **server** companion whose execution requires Vapor; it does not turn WASI into a Vapor HTTP server. Planned `Swift-JSON-Collections` would depend on Swift-JSON but not on either `JSONVapor` or Swift-Liquid. Sources (JSON files, Fluent, APIs) would be adapters, not new core language features.

Do not introduce Content Collections, live filesystem watchers, migrations, ORM, template compilation or network fetching into JSONVapor v0.1. A future example can demonstrate JSON -> validated collection -> Liquid -> Vapor while preserving separate package boundaries and stage-specific exactness policies.
