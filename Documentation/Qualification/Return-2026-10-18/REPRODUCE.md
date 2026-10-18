# Inspect and reproduce this HOLD return

From the extracted archive root, verify every included file:

```sh
shasum -a 256 -c MANIFEST.sha256
git bundle verify SRC/qualification.bundle
git clone --branch codex/v0-native-qualification-return SRC/qualification.bundle /tmp/Swift-JSON-Vapor-review
```

`git bundle verify` may require running inside a Git repository; cloning the self-contained bundle is also a complete object/connectivity check. The clone contains the original import, the freeze and final return commits. The bundle includes both the recorded current main and the return branch. `SRC/source.patch` is the cumulative diff from the original import to the final return; apply it only to that original import, not to the final checkout. `REPO_STATE.json` records both the original and externally changed main state.

`SRC/Swift-JSON-Vapor/` is the full committed source, including all original tests. `SRC/source-sha256.json` identifies every file. Its `MANIFEST.sha256` checks source files except itself. The outer archive manifest covers that inner manifest too. `SRC/candidate-baseline.tar` and BASELINE_FREEZE.json preserve the initial input separately.

The graph diagnostic commands, timeouts and cache location are in `Reproducers/GraphResolution/README.md`. Every `LOGS/<label>.json` receipt records exact argv/cwd, exit status, elapsed time, selected environment, root lock status and the identity of its complete source-hash map. Combined stdout/stderr is in the paired `.log`. JSON-only resolution is the sole successful dependency resolution; it is not an integration test.

After G0 succeeds on a qualified host, use the commands and ordered criteria in CODEX_KICKOFF.md. Debug/Release, consumer, actual HTTP, each sanitizer, and each Linux architecture require separate new receipts. Acquire fixtures explicitly with the unchanged Git-blob verifier only when resuming G5. Benchmark execution must use verified local bytes and must not fetch. Do not present any supplied test definition, this staged/extracted static check or a CI plan as an executed native test.

To recreate the archive from the clean Git clone with the saved evidence, copy `LOGS/` contents into `.qualification/2026-10-18/` and `SRC/candidate-baseline.tar` into that directory. Then run:

```sh
python3 Scripts/make_return.py
```

The packaging script checks clean Git status and the recorded main ref, creates the full source/patch/bundle, stages the evidence, runs a static bootstrap check on the copied source, generates the outer manifest, then extracts the resulting ZIP and verifies all file/source digests and the static check. It does not fetch or run SwiftPM. ZIP byte hashes can differ between recreations because file metadata and later logs can differ; source and evidence digests are the comparison authority. Keep cache data and downloaded fixture bytes out of the archive.
