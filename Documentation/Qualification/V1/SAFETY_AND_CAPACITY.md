# Native safety lanes and disk capacity

## Capacity is a measured prerequisite

V0.5's last audit recorded 898,940,928 bytes free; final Debug/Release receipts recorded roughly 2.4–2.6 billion bytes. New instrumented dependency graphs can require materially more space than that remaining capacity. Measure the actual current state before launching builds.

Inventory only known task-owned roots: this repository's .qualification lane scratch/build outputs, owned temporary public consumer, and new V1 artifact roots. Record free space, sizes, intended build parallelism and expected lane footprint. Determine a viable capacity reserve from observed artifact sizes, including source checkout, native output, log and archive headroom. A downloaded image/VM also consumes host storage.

Preserve V0.5's archived source, locks, logs, executable identities and successful command evidence first. Reproducible native build products can be removed with an exact owned-path list and before/after capacity receipt. Do not remove tracked source, genuine locks, credentials, downloaded fixtures, system tools, shared caches or other projects. Do not remove a binary before the tests/wire witnesses that need it; hash it and retain provenance before later reclamation.

Run one heavy graph at a time with appropriate job count. Share verified immutable repository source where supported, but use independent writable compiler/object/module outputs for Debug, Release, ASan and TSan. Cache warmth and cleanup must be documented. If local space remains insufficient, use an already available qualified host or mark that lane capacity-blocked; continue independent work.

## AddressSanitizer

Compile the full root graph with supported SwiftPM address instrumentation in a dedicated lane, then execute the complete adapter suite, including exact/key/resource/adverse and concurrency witnesses. A proposed command shape is `swift test -c debug --sanitize address -j 4 --force-resolved-versions`, routed through the portable recorder. Validate supported syntax on the actual toolchain before launch.

Preserve compiler/link flags, loaded runtime identity, output, test counts, exit status and sanitizer environment. Confirm the executable is instrumented rather than accidentally reusing ordinary objects. Run the instrumented demo's TCP witnesses if supported and storage permits; report that as a separate sublane from the full suite. Do not translate unit-suite ASan into a sanitized HTTP pass.

Do not suppress reports, disable checks or silently retry with fewer tests to obtain a pass. Minimize a real report with its exact input/source/tool/lock and determine whether it belongs to adapter, engine, dependency or instrumentation before changing code.

## ThreadSanitizer

Use separate thread-instrumented scratch/module outputs and record actual flags/runtime. Build the actual full dependency graph, then run the relevant immutable codec/schema, per-invocation metadata, registration isolation, concurrent HTTP and cancellation tests. Prefer the full suite if supported; a selected suite must list included/omitted functions and its rationale.

A compiler/dependency error before execution is a blocked instrumentation lane, not an adapter race and not a sanitizer pass. Earlier sibling-project context reported a Swift Collections RigidDeque/TSan interaction; treat that only as a lead if the current command reproduces it. Do not predeclare it blocked. Retain an ordinary-build control and minimize the exact failing dependency revision/instrumentation. Draft an upstream-ready report locally; do not submit it.

No broad suppressions, unchecked Sendable, disabled lifetime/concurrency checks, compiler replacement, transitive pin downgrade or upstream edit. Keep normal qualified behavior intact.

## Compiler diagnostics

Discover supported warnings-as-errors and strict-memory options using bounded version/help probes outside problematic plugin roots or through isolated recorder paths. Record flags and diagnostic scope. Separate adapter-owned Swift diagnostics from known dependency/foreign-language diagnostics, retaining the complete output and any exclusions. If a strict flag is unavailable, mark unsupported rather than passed. If a failure is due to tooling/dependencies, minimize it separately; do not redesign the engine or patch upstream.

Every safety lane has its own source/lock/tool identity, executed function/case counts and passed/failed/blocked/not-run status. Ordinary Debug/Release correctness does not substitute for instrumented execution.
