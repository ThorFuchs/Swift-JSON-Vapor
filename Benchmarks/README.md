# Benchmarks

Mirrors Vapor's own content-coder benchmarks (`content.JSONEncoder-single-item`,
`content.JSONDecoder-single-item`, `decode-JSON-array-of-100` in Vapor's
`Benchmarks/`). It uses the same harness, [ordo-one/benchmark](https://github.com/ordo-one/benchmark).
Each workload runs twice: once with Vapor 5's default `application/json` coder
(Foundation `JSONEncoder`/`JSONDecoder` with ISO-8601 dates) and once with
`JSONVaporContentCoder`. Both are called through Vapor's `ContentEncoder`/`ContentDecoder` protocols.

This is a standalone package, so the `JSONVapor` library gains no dependency.
Both coders must round-trip the fixture before anything is timed.

```sh
# Malloc counts (and instructions where the host exposes hardware counters):
swift package --package-path Benchmarks --allow-writing-to-package-directory benchmark baseline update counts
# Wall clock:
BENCHMARK_MODE=time swift package --package-path Benchmarks --allow-writing-to-package-directory benchmark baseline update time
swift package --package-path Benchmarks benchmark baseline read time --format markdown
```

`BENCHMARK_MODE=smoke` runs every benchmark once.

CI (`.github/workflows/benchmarks.yml`, Linux only) compares malloc counts of a pull
request with its base and fails on a regression above 2% at p90. Wall-clock runs
on `main` are informative only. Swift-JSON's own cross-library comparison
(Foundation, swift-yyjson, IkigaJSON) lives in Swift-JSON's `Tools/ComparativeBenchmarks`.
