# ADR-003 — Small open benchmark, not an engine performance claim

**Status:** initial reproducible microbenchmark harness included; no executed results.

Compare `JSONParser` / `YYJSONValue` / `JSONSerialization` on pinned original `twitter`, `citm_catalog`, `canada` bytes in a DOM construction lane, with exact semantic roundtrip checked before timing; keep typed Codable on one deterministic Swift model, measured over full bytes-to-model operation. Future: schema validation and Vapor request->response lanes. NewCodable remains explicitly `not-run` until a pinned experimental consumer can be compiled and independently verified.

Do not copy the Vapor maintainer's historical M6/EPYC results into new run receipts; their setups and typed models may differ. Do not treat raw C yyjson parse speeds as YYJSONDecoder or Vapor HTTP results. Report the measurement tool's own limits: the bootstrap `DispatchTime` clock does not measure CPU instructions, malloc count or RSS.

Repository's `Tools/Benchmarks` package owns *development-only* YYJSON. No `YYJSON`/C target, version requirement or `@unchecked Sendable` shim may appear in the shipping root package. More rigorous cross-language and heterogeneous performance work belongs to EngineBench rather than this demonstration.
