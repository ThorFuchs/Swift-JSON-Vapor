# Commands and environment capture

On a qualified macOS 27 / Xcode 27.2 host:

```sh
export DEVELOPER_DIR=/Applications/Xcode_27.2.app/Contents/Developer
which swift
swift --version
xcodebuild -version
xcrun --show-sdk-path
python3 Scripts/check_bootstrap.py
swift package resolve
swift test -c debug
swift test -c release
swift build -c release --package-path Examples/VaporServer
python3 Tools/Benchmarks/Scripts/fetch_fixtures.py
swift run -c release --package-path Tools/Benchmarks JSONVaporBench Tools/Benchmarks/Fixtures 30 > .build/benchmark-results.jsonl
```

The benchmark and demo `--package-path` commands are independent root packages with additional dependency graph work. Run them serially; don't invoke benchmark builds while Vapor root graph resolution is in progress. If native SwiftPM dependency resolution stalls under the selected Xcode, establish Vapor-only, JSON-only and combined graph reproducers, retain per-attempt timeouts and source pins.

On Ubuntu 24.04 x86_64 or ARM64 with an actual official Swift 6.4 runtime:

```sh
swift --version
python3 Scripts/check_bootstrap.py
swift test -c debug
swift test -c release
swift build -c release --package-path Examples/VaporServer
```

Do not run any release or documentation-publishing command automatically. CI configuration is an executable **proposal**, not proof its hosted runner image exists with the requisite toolchain. Requalify after runner changes.
