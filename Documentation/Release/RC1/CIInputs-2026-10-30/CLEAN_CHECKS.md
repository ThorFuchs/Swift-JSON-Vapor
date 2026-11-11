# Required clean checks — prepared, not executed

Use only a separately authorized clean native runner for each platform. Before execution, identify the exact reviewed candidate commit/tree and lock hashes; verify the checkout is clean, has the expected repository name for SwiftPM's local package identity, and contains no inherited build products. Record the provider architecture, OS/image identity, free disk, source and lock hashes. A runner label, a source snapshot without Git metadata, or an emulated guest does not by itself establish this gate.

Both disabled jobs set `PYTHONOPTIMIZE=0` because some existing qualification and export checks use Python assertions. Preserve that setting for a manual clean run; profile identity requirements themselves are explicit checks and remain active under optimized Python.

## macOS ARM64

Use a native ARM64 runner with Xcode 27.2 build 27B48, macOS SDK 27.2 and the separately installed Swift 6.4.0 release package manager. The disabled workflow selects `DEVELOPER_DIR=/Applications/Xcode_27.2.app/Contents/Developer`; its bootstrap and `ci_prepare_profile.py` fail on the checked-in tool or library identities. Confirm actual `xcodebuild`/SDK paths, capacity and build time before counting the lane. Run the disabled recipe's profile discovery and ordinary qualification only after the specific workflow/ref is authorized:

```sh
python3 -B Scripts/ci_prepare_profile.py --platform macos --architecture arm64 --output .qualification/V1/profile.json
python3 -B Scripts/ci_qualify.py --profile .qualification/V1/profile.json --evidence-dir .qualification/V1
```

The macOS bootstrap is intentionally restricted to an ephemeral GitHub Actions runner; do not run it on the maintainer's Mac. The ordinary recipe checks Debug and Release, a fresh outside-root consumer, the demo and real TCP, with separate scratch paths and disk guards. Export the allowlisted evidence, validate its manifest and check the actual case counts, lock/checkout identities and TCP witnesses. The recipe fails on its first unsuccessful lane; a failure does not imply later lanes ran.

## Linux x86_64

Use the official pinned Swift 6.4.0 image and verified native amd64 host. In a disposable root container, run the snapshot bootstrap and profile discovery, then the same ordinary qualification:

```sh
bash Scripts/ci_linux_python_bootstrap.sh
python3 -B Scripts/ci_prepare_profile.py --platform linux --architecture x86_64 --output .qualification/V1/profile.json
python3 -B Scripts/ci_qualify.py --profile .qualification/V1/profile.json --evidence-dir .qualification/V1
```

The bootstrap verifies the signed snapshot index/package manifests before installation. Capture the observed image child, installed inventory and binary hashes; the configured child digest is an expected value, not independent proof of what the provider actually ran. Preserve the consumer's own generated lock even if its build/run fails. Export and inspect actual logs and HTTP receipts. Linux ARM64 is not a required RC1 lane.

## Separate safety and diagnostics

The ordinary recipe does **not** execute the safety or adapter-diagnostic gates. On each required native platform, prepare isolated ordinary modules and run the five-source `check_adapter_diagnostics.py` with recorded dependency provenance, then run the full shipping suite under ASan in a separate address-instrumented lane. Verify the actual test executable, shipping objects and loaded sanitizer runtime; preserve the test log, graph and nonzero executed-case count. The [earlier Linux run](../LinuxASan-2026-10-30/README.md) records the empty-XCTest leak and the supported Swift Testing-only selection. Before using that selection, verify that the candidate contains no XCTest cases; a future XCTest case cannot silently be omitted. Do not disable LeakSanitizer or suppress the finding. At least one required platform also needs an instrumented demo and real TCP witnesses, with runtime loading proved in the actual server process.

Retain the macOS and Linux TSan compiler failures and isolated controls. Do not repeat an unchanged blocked attempt; a materially changed prerequisite requires a separately recorded lane. A specific D03 exception can be considered only after all other requirements pass, with explicit owner acceptance and disclosure that runtime race checking remains unqualified.

Export actual locks, profiles, source maps, command outputs, failure logs and runtime/HTTP evidence. Verify artifact hashes after transfer and ensure no rejected body, secret or credentials are published. Hosted execution, artifact upload, safety qualification, candidate approval, CI enablement and public release are distinct outcomes. Preparing this runbook authorizes none of them.
