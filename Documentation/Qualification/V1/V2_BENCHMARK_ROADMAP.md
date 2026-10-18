# V2 focused benchmark programme

Retain the original community objective after portable native qualification: a small correctness-gated comparison, separate from EngineBench and absent from the shipping graph. V1 does not execute performance claims.

1. Preserve pinned original twitter.json, citm_catalog.json and canada.json source identities. Explicit acquisition verifies immutable Git blobs and SHA-256; run entry revalidates all input bytes without fetching. Record peer sources and genuine benchmark lock.
2. Compile and qualify each actual peer API. Parser/value-construction is a separate boundary from complete bytes-to-typed-model decoding. The current synthetic 1,024-record typed fixture is useful but does not reproduce a real twitter model benchmark. Implement a matched model and account for decoded fields/work before a reproduction claim.
3. Retain exact semantic parity gates and classify unsupported domains. A peer's round-trip difference can come from its representation or serializer, so report that boundary precisely rather than infer that its parser is incorrect. Separate ordinary compatible fixtures from exact-decimal/key adversarial fixtures.
4. Consume complete decoded results with an observable deterministic checksum outside the measured interval, inspect optimization/work-elimination risk and retain raw samples plus summaries. Balance/rotate engine order, warmups and repeated rounds; record CPU, OS, compiler, power/thermal/load state, memory policy and fixture hashes. Wall-clock samples alone do not supply allocations or CPU-time counters.
5. Keep schema compile/evaluate and HTTP throughput as separately implemented/qualified harnesses. NewCodable remains not-run until a pinned compatible adapter is compiled and executed. Historical maintainer numbers stay historical; no copied timing is a local reproduction.

The V2 return should include executable fixture/peer verification, raw sample data, exact model/output checksums, explicit comparison eligibility and a narrow interpretation. Publication/outreach and any broader EngineBench integration remain separate decisions.
