# API boundary

V2 changes no JSONVapor public symbol, shipping Sources/Tests, root/demo manifests or locks, consumer template or upstream checkout. The accepted shipping root remains two direct packages and one JSONVapor library product. macOS 27 and both upstream pins remain fixed. Benchmark-only swift-yyjson 0.6.0 is reachable only from the independent Tools package.

Tools/Benchmarks now has an internal BenchmarkCore target for actual peer constructors and opaque full sinks plus the executable harness. Its public Swift declarations are only cross-target implementation boundaries inside this independent development package, not a new shipping product. It calls released public JSON/YYJSON APIs, including public finite parsing options/resource errors. It adds no unsafe Sendable assertion or private/reflection access. Unknown execution failures retain their type; declared syntax/model incompatibility is distinguished from resource/configuration/correctness failure.
