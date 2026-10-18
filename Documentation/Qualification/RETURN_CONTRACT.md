# Codex return package format

Create exactly one review archive named `Swift-JSON-Vapor-V0-Return-YYYY-MM-DD.zip`. Include the full repository source **minus** `.build` and fetched benchmark fixture data unless legal/provenance review explicitly allows distributing them. Include:

```text
RETURN.md                   # executive summary and GO/HOLD disposition
REPO_STATE.json             # base/final sha, branch, dirt, upstream pins, lock digest
TEST_MATRIX.json            # every gate: passed/failed/blocked/not-run with evidence paths
API_DIFF.md                 # public symbol/API review
ERROR_POLICY.md             # HTTP failure/status/log contract
PLATFORM_MATRIX.md          # actual Swift/SDK/runtime/platform results
BENCHMARK/                 # self-contained JSONL + fixture hashes + methodology (if run)
LOGS/                       # stdout/stderr, environment and exact commands
SRC/                        # source checkout / patch / git bundle as feasible
MANIFEST.sha256             # every archived file but itself
```

All numbers must identify their measurement source and exact fixture. Historical issue #3598 numbers are external references, not local benchmark evidence. A failed or unavailable sanitizer does not become a pass because Debug passed. TSan blocked on Swift Collections or another dependency must include a minimized isolated reproducer; do not modify upstream to conceal it.

Maintain source SHA-256 digests for every tested build configuration, and tie each receipt to the tested source. No push, tag, GitHub repo creation, issue or PR without explicit approval. When green, propose a maintainer release decision rather than publishing automatically.
