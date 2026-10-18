# Exactness and Codable — a deliberately visible division

Swift-JSON's `JSON` value model preserves exact bounded decimal mathematics, decoded Unicode scalar key spelling and object insertion order. Ordinary Foundation JSON models and Swift's `String`-keyed dictionaries can collapse distinctions or coerce numbers. JSONVapor must never silently use these as intermediate stages in its **exact** path.

`JSONVaporCodec.parse(_:)` and `.serialize(_:)` retain JSON semantics; writer may normalize numeric spellings. A caller needing exact source *byte* identity must preserve its original `Data` separately; normalized JSON is not source-byte preservation.

For `Codable`, the **requested Swift type is authoritative**. The native JSONValueDecoder intentionally narrows exact decimal values into integer/float/Decimal model fields under its own documented rules. Swift String equality conflates canonical-equivalent keys; native string-key dictionary decoding may reject scalar-distinct keys. This should be a **loud error** rather than quietly choosing one member. Never describe typed Codable projection as unconditionally lossless.

Examples to preserve:

```json
{"large":9007199254740993,"fraction":0.1,"é":1,"e\u0301":2}
```

- Exact JSON: four separate values including two scalar-distinct keys.
- Codable `[String: Double]`: **not** a viable substitute for exact JSON.
- Client `Float/Double`: possible finite rounding; no mathematical 0.1 guarantee.
- Dates: default JSONVapor codec opts into ISO-8601 by design; test against Vapor's existing defaults for representation differences before promising drop-in parity.

`ContentEncoder`/`ContentDecoder` generic overloads must forward request `userInfo`; the bootstrap copies immutable JSONCodingOptions and merges the caller's values, preserving isolation. A higher-level userInfo policy and overlapping Date/data strategy tests are mandatory release tasks.

### Gate X: adversarial equality

Test `Int.max`, `UInt64.max`, a greater-than-UInt64 decimal, negative zero, exponent, 0.1, escaped/mixed UTF-8 keys, duplicate decoded keys, present-null vs absent, dates, binary Data, Unicode supplementary-plane strings, heterogeneous arrays, nested objects and malformed endings. Assert **terminal** failures and no partial HTTP output. Every exactness/compatibility test must distinguish unsupported representation from operational quota exhaustion.
