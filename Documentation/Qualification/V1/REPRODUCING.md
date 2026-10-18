# V1 local reproduction

The accepted V0.5 root lock is unchanged: SHA-256 `39c1d6ce9303f163552975b79685861f0a95e165967e4413ba6c555e98faa1d6`. Use Swift-JSON 1.5.1 and Vapor 5.0.0-beta.4. Preserve macOS 27. No benchmark or release command is part of this recipe.

`Profiles/macos.json` preserves the proven installed Swift 6.4 release PM entry, Xcode 27.2 compiler driver, SDK and manifest/plugin libraries. Their actual version strings differ; receipts retain both. Adapt absolute paths on a different Mac. `Profiles/linux.template.json` is an unqualified schema template, not a Linux execution receipt. Replace it with actual native Linux Swift 6.4 tools; the runner rejects an OS/architecture mismatch and Apple role placeholders. Do not use a Mac profile or Mac executable on Linux.

Inventory capacity first. Our initial free space was 2.62 GB, dropped below 1 GB between commands, and varied with other host activity. Exact owned cleanup paths, preserved identities and before/after capacity are in the return's LOGS. One heavy graph ran at a time, generally with two jobs. No whole-host isolation or benchmark claim follows from these timings.

```sh
python3 Scripts/test_qualification_tools.py
python3 Scripts/qualify.py --profile /absolute/profile.json --wave LOCAL --label debug --lane debug --timeout 1800 --disk-floor-bytes 500000000 -- swift test -c debug -j 2 --force-resolved-versions
python3 Scripts/qualify.py --profile /absolute/profile.json --wave LOCAL --label release --lane release --timeout 1800 --disk-floor-bytes 500000000 -- swift test -c release -j 2 --force-resolved-versions
python3 Scripts/qualify.py --profile /absolute/profile.json --wave LOCAL --label demo-build --lane demo --package Examples/VaporServer --timeout 1800 -- swift build -c debug -j 2 --force-resolved-versions
python3 Scripts/qualify.py --profile /absolute/profile.json --wave LOCAL --label demo-bin --lane demo --package Examples/VaporServer -- swift build -c debug --show-bin-path --force-resolved-versions
python3 Scripts/discover_executable.py --query-receipt .qualification/LOCAL/demo-bin.json --build-receipt .qualification/LOCAL/demo-build.json --product VaporJSONExample --output .qualification/LOCAL/demo-binary.json
```

Read `demo-binary.json` for the actual absolute executable, then pass that exact value:

```sh
python3 Scripts/qualify.py --profile /absolute/profile.json --wave LOCAL --label tcp --lane demo --package Examples/VaporServer --timeout 180 -- python3 Scripts/http_witness.py --binary /actual/discovered/executable --output /absolute/HTTP --source-root /absolute/Swift-JSON-Vapor --discovery-receipt /absolute/Swift-JSON-Vapor/.qualification/LOCAL/demo-binary.json
```

The harness verifies the discovery receipt and binary hash, starts the demo outside the checkout on ephemeral loopback, and stops its owned process group. Its 60 witnesses include exact numbers/scalar keys, full-body/schema admission, bounded resource/error classifications, four confidentiality sentinels, cancellation at element 512, truncated transport, and 16 barrier-released successes plus an independent failure. The pinned HTTP/1.1 cancellation fallback remains exactly empty 500, content-length zero and connection close; a generic 5xx or timeout does not pass.

Use fresh lanes for `--sanitize address` and `--sanitize thread`, and include the flag in every SwiftPM build/test/bin-path command in that lane. Record loaded sanitizer runtime identities (`--environment DYLD_PRINT_LIBRARIES=1` on macOS; an appropriate supported loader probe on Linux), full output and test counts. Do not reuse ordinary objects or combine sanitizer outputs. `Scripts/inspect_native_artifact.py` checks executable imports, merged adapter/engine/schema/Vapor objects and actual loader records before cleanup. Separate instrumented TCP from suite-only execution.

The source-only warming helper requires a verified graph receipt and copies repositories/checkouts/cache only. Git alternates can point to retained backing repositories; preserve those while dependent lanes remain. `reclaim_lane.py` requires completed-command evidence, takes the wave lock, hashes every output file, then removes only that lane's reproducible `scratch/out`. It deliberately refuses failed-lane cleanup without a separate evidence-preservation decision.

The independent public consumer template remains `Examples/PublicConsumer`. The accepted V0.5 outside-root execution/source/lock is preserved in this return, not counted as a fresh V1 run. `ci_qualify.py` prepares an outside-root consumer, generates its own genuine lock and verifies all graph heads when actually invoked. Both prepared workflows are manual-only and constant-disabled; local `--plan-only` checks are not native or CI passes. Resource provenance is in `CI_RESOURCE_PROVENANCE.json`; no remote run was dispatched.
