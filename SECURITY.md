# Security policy — prerelease

There is no released security-supported version of this integration yet. Report potentially sensitive vulnerabilities privately to [thorfuchs@outlook.com](mailto:thorfuchs@outlook.com). Do not send vulnerability details or untrusted customer data in public issues. Reproduction reports should use generated fixtures without secrets. No guaranteed response or resolution timeframe is currently specified.

The package enforces Swift-JSON's operation limits and relies on Vapor's transport/body limit for HTTP admission. These are independent bounded operations, not a complete CPU time, RSS or network rate limit. Do not assert that Swift-JSON's finite quotas prevent all denial of service attacks or that successful JSON Schema validation makes HTML content safe. A host controls auth, response status, request size, logging and redaction.
