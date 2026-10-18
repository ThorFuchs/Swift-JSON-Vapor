# SwiftPM recovery using the demonstrated sibling profile

These are proposed V0.5 commands, not executed JSONVapor passes. Historical receipts under Reference were executed for Swift-Liquid-Vapor on 16 October.

## Correct the recorder first

Scripts/qualify.py currently prepends Xcode bin to PATH and overwrites SDKROOT. Add explicit package-manager, compiler, SDK and manifest-library roles. Validate paths, preserve explicit selections and record actual launched tools. Keep the swiftc invocation path even if it is a symlink. Never invoke swift-frontend as its replacement.

Record exact argv/cwd, absolute PM and child executable versions/hashes, compiler driver, SDK/Xcode version, ManifestAPI/PluginAPI file hashes, SWIFT_EXEC and SWIFTPM_CUSTOM_LIBS_DIR. Preserve command start/end, elapsed time, timeout/process-group termination, output hash and sample. Record source maps/Git state and package-specific lock before/after, including the reproducer lock rather than only root Package.resolved. Successful resolution may legitimately add a lock and change the source map; document that change.

Serialize this wave's commands with a per-wave workspace lock. The old script only instructs callers to serialize; it does not enforce it. Use dedicated scratch/cache/configuration/security/module-cache paths, record warm/seeded cache provenance and observed job overlap. Do not kill unrelated jobs, purge shared caches or claim whole-host exclusivity. Isolate help/plugin probes too.

## Historical profile to validate locally

```sh
jsonvapor_pm=/Users/thorfuchs/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin/swift
jsonvapor_dev=/Applications/Xcode-beta.app/Contents/Developer
jsonvapor_compiler="$jsonvapor_dev/Toolchains/XcodeDefault.xctoolchain/usr/bin/swiftc"
jsonvapor_sdk="$jsonvapor_dev/Platforms/MacOSX.platform/Developer/SDKs/MacOSX27.2.sdk"
jsonvapor_pm_libs="$jsonvapor_dev/Toolchains/XcodeDefault.xctoolchain/usr/lib/swift/pm"
```

Discover current installed paths when different, preserving the role mapping. Use command-local environment selection without changing installed tools or global configuration. Through the corrected recorder, capture both compiler and PM version:

```sh
env DEVELOPER_DIR="$jsonvapor_dev" SDKROOT="$jsonvapor_sdk" \
  SWIFT_EXEC="$jsonvapor_compiler" SWIFTPM_CUSTOM_LIBS_DIR="$jsonvapor_pm_libs" \
  "$jsonvapor_pm" --version

env DEVELOPER_DIR="$jsonvapor_dev" SDKROOT="$jsonvapor_sdk" \
  SWIFT_EXEC="$jsonvapor_compiler" SWIFTPM_CUSTOM_LIBS_DIR="$jsonvapor_pm_libs" \
  "$jsonvapor_pm" package --version
```

The release PM's own historical PackageDescription module had a separate SDK mismatch. Explicit Xcode manifest/plugin selection was necessary. Keep sandboxing and SDK checks enabled; do not copy libraries or claim a compiler version alone proves the profile.

## Serial resolution route

Run a small JSON-only manifest control first in independent writable paths. Then a bounded Vapor-only command has this shape; the recorder must wrap it and preserve the environment:

```sh
env DEVELOPER_DIR="$jsonvapor_dev" SDKROOT="$jsonvapor_sdk" \
  SWIFT_EXEC="$jsonvapor_compiler" SWIFTPM_CUSTOM_LIBS_DIR="$jsonvapor_pm_libs" \
  CLANG_MODULE_CACHE_PATH="$PWD/.qualification/V0_5/vapor/modules" \
  SWIFTPM_MODULECACHE_OVERRIDE="$PWD/.qualification/V0_5/vapor/modules" \
  "$jsonvapor_pm" package \
    --package-path Reproducers/GraphResolution/VaporOnly \
    --scratch-path "$PWD/.qualification/V0_5/vapor/scratch" \
    --cache-path "$PWD/.qualification/V0_5/vapor/cache" \
    --config-path "$PWD/.qualification/V0_5/vapor/configuration" \
    --security-path "$PWD/.qualification/V0_5/vapor/security" \
    --manifest-cache local --very-verbose resolve
```

Create directories first. Proposed bounds: 120 seconds for JSON-only, 480 each for Vapor-only and root. Next use --package-path . and separate root paths. No need to rerun the combined dependency-only probe if the real root resolves. Save a short sample before terminating a stall. Avoid deprecated --skip-update unless deliberately comparing that variable.

Generate the real root lock normally, verify direct revisions and all checkout heads, then repeat resolution and report stable pin states. Never seed a sibling or invented lock. Subsequent replay may use the genuine root lock just generated. Use the same recorded profile and graph for native build/tests; record separate-package example/consumer graphs independently.

If the historical route fails or is unavailable, allow at most one additional controlled comparison with a stated changed variable: another identified installed Swift 6.4 PM or an already available real official Swift 6.4 Linux host. Record image/distro/architecture and actual tool versions. Docker client availability is not a running daemon. Do not force new infrastructure or dependency changes to avoid HOLD.

Still blocked: return exact minimal root, logs, tool/environment/source hashes and bounded sample. Keep downstream gates blocked and root lock absent. No internal-cause diagnosis from the last named dependency or a timeout alone.
