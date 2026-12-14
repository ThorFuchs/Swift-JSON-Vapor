# Security policy

## Reporting a vulnerability

Use GitHub's private vulnerability reporting: [Security → Report a vulnerability](https://github.com/ThorFuchs/Swift-JSON-Vapor/security/advisories/new). Do not put exploit details, credentials or real customer data in public issues. Include the package versions from your `Package.resolved`, your platform and `swift --version`, and a minimal generated reproducer.

Reports get best-effort review; there is no guaranteed response time.

If the problem is in Swift-JSON's parser, writer or schema engine rather than in this adapter, report it to [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON/security) instead.

## Supported versions

| Line | Vapor | Branch | Supported |
|---|---|---|---|
| 2.x | 5 | `main` | Latest release; while Vapor 5 is in beta, only the latest `2.0.0-beta.N` |
| 1.x | 4 | `vapor4` | Latest 1.x release |

## Scope

The adapter enforces Swift-JSON's finite parsing, coding, writing and schema limits and relies on Vapor for body size and transport limits. These are logical limits, not a CPU, memory or rate limit, and they do not prevent every denial-of-service attack. A valid JSON Schema verdict does not make content safe for HTML. Your application owns authentication, logging and redaction; the adapter never logs request bodies and its error reasons never contain them.
