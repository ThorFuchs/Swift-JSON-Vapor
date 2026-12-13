# ADR 0001: Lean community baseline

- Status: accepted by the maintainer on 2026-12-13
- Replaces: the RC1 qualification process and exact-pin policy (see tag `archive/pre-lean-2026-12`)

## Context

The adapter is about 270 lines of code, but `main` carried about 60 MB of qualification dossiers, benchmark tooling, reproducers and control documents. It pinned Swift-JSON 1.9.0 and Vapor 5.0.0-beta.4 exactly. Vapor has since reached 5.0.0-beta.6 and Swift-JSON 1.12.1. Exact pins in a library make it hard for applications to resolve the adapter together with other packages.

The goal of this package is a contribution to the Swift on Server community: Vapor users can opt in to Swift-JSON. Vapor's maintainers plan to adopt the new Swift `Codable` design and explicitly support custom content coders ([vapor/vapor#3598](https://github.com/vapor/vapor/issues/3598)), so this package offers an option, not a replacement.

## Decision

1. `main` keeps only the package, its tests, one example and short documentation. Earlier records stay at the tag `archive/pre-lean-2026-12`.
2. Dependencies use version ranges: Swift-JSON `from: "1.12.1"`, Vapor `from: "5.0.0-beta.6"`.
3. Linux (x86_64 and arm64) is the primary platform. macOS is supported at Vapor 5's minimum (macOS 27). iOS is out of scope.
4. Evidence is CI on GitHub-hosted runners plus `swift test`; no separate evidence formats.
5. Performance claims are made only with a reproducible, published benchmark. Benchmarks live outside the shipping package.

## Consequences

- The package can be tagged as soon as CI is green and the maintainer approves.
- Historical RC1 results do not qualify the new dependency graph; the new CI does.
