# ADR 0003: One release line per Vapor major

- Status: accepted by the maintainer on 2026-12-14

## Context

Vapor 4 is the stable, widely deployed version; Vapor 5 is in beta. The maintainer wants the adapter for both. One SwiftPM package cannot depend on two major versions of Vapor, and a repository exposes only its root package to URL dependencies. The Vapor-specific part of the adapter is small (about 120 lines); the codec and schema wrappers do not depend on Vapor.

## Decision

1. One repository, two branches: `main` targets Vapor 5, `vapor4` targets Vapor 4.
2. The adapter's major version tracks the Vapor major: `1.x` for Vapor 4, `2.x` for Vapor 5. While Vapor 5 is in beta, `main` releases `2.0.0-beta.N`; `2.0.0` follows Vapor 5.0.0 final.
3. Both lines keep the same public API names (`JSONVaporCodec`, `JSONVaporContentCoder`, `JSONVaporResponse`, `JSONVaporSchema`, `JSONVaporRequestError`, `Request.parseExactJSON`) and the same HTTP status behavior (ADR 0002). Differences follow Vapor's own API (for example `ByteBuffer` and `ContentConfiguration.global` in Vapor 4).
4. Platform floors follow the stricter of Swift-JSON and the Vapor major: Linux and macOS 15 for `1.x`, Linux and macOS 27 for `2.x`.
5. Fixes land on `main` first and are ported to `vapor4`. Each branch runs its own CI.

## Consequences

- Applications pick the line with their Vapor version, `from: "1.0.0"` or `from: "2.0.0-beta.1"`, as with other Vapor ecosystem packages.
- The small Vapor-specific code exists twice. When Vapor 4 reaches end of life, `vapor4` stops receiving fixes.
