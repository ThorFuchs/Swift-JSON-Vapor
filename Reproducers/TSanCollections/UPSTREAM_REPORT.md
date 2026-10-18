# Local draft — not submitted

Suggested title: Swift 6.4 Xcode 27.2 thread instrumentation rejects Swift Collections 1.6.0 RigidArray.SubrangeConsumer deinit

Host: native Apple M1 Max ARM64, macOS 27. Swift PM entry is the installed Swift 6.4.0 release distribution; its actual package-manager child identifies as Swift 6.4.0-dev. Compiler is Apple Swift 6.4 (swiftlang-6.4.0.34.1 clang-2100.3.34.1), Xcode 27.2 build 27B5019j, MacOSX27.2 SDK. The qualification profile explicitly selects PM, compiler, SDK and Xcode manifest/plugin libraries; these roles and hashes are retained separately.

Swift Collections exact version 1.6.0 / revision a0cb0954ecb21e4e31b0070e6ed5674e8556685a, trait UnstableContainersPreview. The attached two-file public-product probe removes the other 30 packages. Ordinary Debug compilation passes. The original full graph and its isolated module-emission replay report the lifetime escape in RigidArray+Consumption.swift at the SubrangeConsumer deinitializer (line 175), pointing to the `_base._pointer.pointee` use at line 183.

Observed diagnostic: `lifetime-dependent variable 'self' escapes its scope`; compiler-generated deinit; dependence on lifetime of argument self. Expected: accepted ordinary source remains compilable under thread instrumentation, or a diagnostic explains an actual source violation independently of instrumentation.

This report isolates compile-time behavior. No adapter tests or TSan runtime race checks execute in the blocked full lane. Normal root Debug and Release suites pass 28 functions / 36 invocations each. No upstream changes, suppressions or pin changes were made. Exact full graph and isolated command output, root/reproducer locks, source hashes, compiler identity and clean checkout/graph receipts accompany the return. A compiler-level single-file reduction is a possible follow-up; this wave's reduction is a one-package public-product reproducer.

The isolated one-package full TSan build also reaches an LLVM verification failure (`Invalid bitcast`, `Broken module found`) while compiling BasicContainers HashTable sources. This is retained as a distinct failure, not substituted for the original lifetime message. `replay_module.py` extracts the actual full-graph emit-module argv, changes output/cache directories, and compares with only `-sanitize=thread` removed: ordinary exits 0; thread exits 1 with the original lifetime message. Its imported modules are identified already-built dependencies; that replay is compile-time isolation, not a new ordinary full-graph or runtime pass.
