# Security policy

## Reporting a vulnerability

Use GitHub's private vulnerability reporting: [Security → Report a vulnerability](https://github.com/ThorFuchs/Swift-JSON-Vapor/security/advisories/new). Do not put exploit details, credentials or real customer data in public issues. Include the package versions from your `Package.resolved`, your platform and `swift --version`, and a minimal generated reproducer.

Reports get best-effort review; there is no guaranteed response time.

If the problem is in Swift-JSON's parser, writer or schema engine rather than in this adapter, report it to [Swift-JSON](https://github.com/ThorFuchs/Swift-JSON/security) instead.

## Supported versions

Fixes target the latest release. Until Vapor 5.0.0 is final, this package stays at 0.x and only the latest 0.x minor release is supported.

## Scope

The adapter enforces Swift-JSON's finite parsing, coding, writing and schema limits and relies on Vapor for body size and transport limits. These are logical limits, not a CPU, memory or rate limit, and they do not prevent every denial-of-service attack. A valid JSON Schema verdict does not make content safe for HTML. Your application owns authentication, logging and redaction; the adapter never logs request bodies and its error reasons never contain them.
