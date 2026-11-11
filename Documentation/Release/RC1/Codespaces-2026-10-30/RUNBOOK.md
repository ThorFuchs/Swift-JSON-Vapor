# Codespaces Linux x86_64 ASan handoff

30 October 2026 · Prepared locally · **Not executed; no Linux pass**

## Scope and authority

Use an owner-authorized private GitHub Codespace for a single native Ubuntu 24.04 x86_64 qualification of the frozen Swift-JSON-Vapor candidate. Run the full shipping ASan suite on the genuine root lock. This is separate from the already-passing macOS ASan suite and TCP demo, and from TSan, Linux ordinary Debug/Release, public consumer, demo and CI gates. Do not enable the disabled workflow, change pins or publish.

The local transfer archive is an explicitly identified **working-tree snapshot**, not a clean commit: it contains the committed base plus the recorded local modifications and untracked documentation/tooling. Its separate preparation record identifies the base, file hashes, patch and archive digest. It carries no `.git` directory, build products, caches, credentials or user data outside the repository. Check the archive digest and all source hashes before use. A later candidate commit must be compared with this exact snapshot before carrying the result forward.

GitHub reported `basicLinux32gb` (2 cores, 8 GB RAM, 32 GB storage) and `standardLinux32gb` (4 cores, 16 GB RAM, 32 GB storage) available to this private repository. Check remaining included quota and spending policy before creation; do not purchase extra capacity. Prefer the smaller machine initially, with an active disk floor. Resource sufficiency is untested. A Codespace and any transfers require a separate owner instruction; stop it after the run and retrieve evidence before its retention expires.

## Host and toolchain admission

1. Verify the selected Codespace in GitHub's UI/API: repository, machine type, OS and provider host architecture. Save a redacted provider receipt. Inside it record `uname -a`, `uname -m`, `lscpu`, `/etc/os-release`, libc version, disk capacity/free bytes, memory, container/VM identity and Swift tool versions. `uname -m` alone is not proof of native execution: reconcile with the provider machine/host evidence and check for translation or emulation. If x86_64 native provenance is not established, label the lane unqualified and stop.
2. Use an identified official **Swift 6.4.0 release** for Ubuntu 24.04 x86_64. The existing disabled CI recipe records the official `swift:6.4.0-noble` index `sha256:31d14d727f4451f25e29bac9c42563a098c39ac66415e8bad970f48038e38aca` and x86_64 child `sha256:c0f537a11191da89cd12dcde5f3900d2375304c3446dad5773034d4a073d2066`. Before use independently verify the index, selected child, image config, platform and executable identities; do not substitute `latest`. If Docker is unavailable, use the official signed 6.4.0 Ubuntu 24.04 x86_64 tarball, verify its signature and record the equivalent toolchain provenance. Do not install a different toolchain as an unrecorded workaround.
3. Transfer the reviewed archive into an isolated working directory, outside the Codespace's default repository checkout. Verify its archive SHA-256 and source map; compare its root `Package.resolved` SHA-256 to `9f502d37661b9baeec99123e3804cd0a5683ecd71dd550a58008379d2db285cd`. The recorder will see a source snapshot without Git metadata; retain the transfer's base-commit and patch records separately and do not describe it as a clean checkout.
4. In the actual execution environment, put the selected `swift` and `swiftc` on `PATH`, then create a **fresh** profile:

```sh
python3 -B Scripts/ci_prepare_profile.py --platform linux --architecture x86_64 --output .qualification/Codespace-ASan/profile.json
```

Retain tool binary hashes and the official distribution/image evidence. The profile command checks the guest and Swift 6.4 but does not itself prove native underlying hardware or exact release provenance.

## Execute and inspect

Create `.qualification/Codespace-ASan/host.json` with the redacted provider/host evidence described above. The following is a proposed command, **not a receipt**. Start only with at least 10 GB free and keep a 3 GB active floor; a capacity stop is a blocker, not a test failure or pass.

```sh
python3 -B Scripts/qualify.py --wave Codespace-ASan --profile .qualification/Codespace-ASan/profile.json --host-evidence .qualification/Codespace-ASan/host.json --label linux-x64-asan --lane linux-x64-asan --timeout 1800 --min-free-bytes 10000000000 --disk-floor-bytes 3000000000 --environment LD_DEBUG=libs -- swift test -c debug --sanitize address -j 2 -Xswiftc -j2 -Xswiftc -gnone -Xcc -g0 --disable-index-store --force-resolved-versions
```

Preserve the raw output and receipt even if it fails. Verify the managed checkouts and genuine lock using the actual scratch path from the receipt:

```sh
python3 -B Scripts/verify_graph.py --scratch-path .qualification/Codespace-ASan/lanes/linux-x64-asan/scratch --package . --output .qualification/Codespace-ASan/graph.json
```

Inspect the actual produced test executable(s) and shipping objects discovered from SwiftPM's output, not a hardcoded macOS path. Retain `file`, `readelf`/`ldd`, sanitizer symbols, runtime identity and loader evidence; distinguish a statically linked runtime from a dynamically loaded one. Review the real nonzero executed test count, failures, sanitizer diagnostics and source/lock hashes. A compiler error, zero tests, unverified runtime, changed lock or unsupported host is not a pass. Use a separate lane for any additional configuration or sanitizer.

Export the receipt directory with `Scripts/export_evidence.py` into a fresh directory outside it, copy the exported receipts and independently verified source/tool/image/host records back, then verify their hashes locally. Do not export credentials, entire home directories, caches or build outputs. An artifact or successful job exit alone is not a qualification disposition.

## Current blockers and handoff

No Codespace has been created, no toolchain installed, no source transferred and no remote test executed. Exact available quota, underlying x86_64 provenance, Docker availability, effective free disk and ASan behavior remain to be checked in the actual environment. The existing `linux.yml` is disabled and does not implement this ASan lane; it remains disabled until separately reviewed and authorized. Linux x86_64 ordinary suites, external consumer, demo/TCP, TSan and clean CI remain separate gates.
