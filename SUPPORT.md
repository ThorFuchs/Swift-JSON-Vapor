# Support and project scope

Swift-JSON-Vapor is an independently maintained, opt-in integration. It is not an official Vapor package or a replacement JSON engine. There is no published security-supported adapter release yet and no response/resolution SLA is promised.

The [README](README.md) names the exact baseline and current evidence. RC1 requires macOS ARM64 and native Linux x86_64; required qualification is still incomplete. Linux ARM64 is deferred. Lower Apple deployment, other operating systems and WASI HTTP are unqualified. Compatibility with one named Vapor beta is not a promise about every Vapor 5 release.

GitHub Issues is the owner-approved channel for reproducible defects and ordinary non-security support once this repository is public. Include the reproducible information in [CONTRIBUTING.md](CONTRIBUTING.md). During local preparation, use the existing maintainer discussion. The actual public repository's Issues URL and availability must be verified before it is advertised as a live support destination; this preview does not assert an operational tracker or hosted documentation URL.

Sensitive vulnerabilities use the private address in [SECURITY.md](SECURITY.md), with generated reproductions and no customer secrets. The security disclosure address is not a guaranteed general support service.

The demo illustrates engineering host policy. Applications still own authentication, TLS, rate limits, transport admission, logging and safe error responses. Finite JSON quotas and successful schema validation are not a complete deployment security guarantee. See [resource and cancellation boundaries](Sources/JSONVapor/Documentation.docc/ResourcesAndCancellation.md).
