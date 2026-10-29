# Getting started

Use this guide with the baseline in [README.md](../README.md). The adapter is an unapproved RC1 preview. Local-checkout installation is supported as a qualification route; no public adapter version is advertised as released.

## Choose a path

Use `JSONVaporCodec.parse` / `serialize`, `Request.parseExactJSON(using:)` and `JSONVaporResponse` for exact JSON values. Use `JSONVaporContentCoder` only when the application deliberately requests a Codable model. Add a reusable `JSONVaporSchema` when the host needs offline schema admission. The [API source catalog](../Sources/JSONVapor/Documentation.docc/JSONVapor.md) explains these boundaries.

The [public-consumer manifest](../Examples/PublicConsumer/Package.swift) shows all direct product imports and exact upstream pins. Its sibling-path locator must point to your actual checkout. Resolve independently; copying a root lock into another package is not public-consumer qualification.

## Ordinary Mac reproduction

Run from the repository root with a profile matching the installed tools. The [approved Mac profile](Release/RC1/MACOS_PROFILE.json) is a host-specific tool-role record, not a portable assumption. For another host, record a truthful profile; native Linux uses explicit native tools with Apple overrides removed. Linux qualification remains unavailable here.

The following commands select a fresh wave and separate configuration lanes. Use new labels/wave names for subsequent runs because receipts are immutable. Preserve adequate start reserve as well as the active floor; these thresholds are guards, not a guarantee that a changing host can complete the build.

```sh
python3 Scripts/qualify.py --wave RC1-Local --profile Documentation/Release/RC1/MACOS_PROFILE.json --label resolve --lane debug --configuration debug --min-free-bytes 3000000000 --disk-floor-bytes 1500000000 -- swift package resolve
python3 Scripts/qualify.py --wave RC1-Local --profile Documentation/Release/RC1/MACOS_PROFILE.json --label debug-tests --lane debug --configuration debug --timeout 1800 --min-free-bytes 3000000000 --disk-floor-bytes 1500000000 -- swift test -c debug -j 2 -Xswiftc -j2 -Xswiftc -gnone -Xcc -g0 --disable-index-store --force-resolved-versions
python3 Scripts/qualify.py --wave RC1-Local --profile Documentation/Release/RC1/MACOS_PROFILE.json --label release-tests --lane release --configuration release --timeout 1800 --min-free-bytes 3000000000 --disk-floor-bytes 1500000000 -- swift test -c release -j 2 -Xswiftc -j2 -Xswiftc -gnone -Xcc -g0 --disable-index-store --force-resolved-versions
```

These commands match the ordinary compilation policy used in the recorded Mac rebaseline: reduced debug-symbol/index storage, ordinary configuration optimization and exact reference resolution. They are not sanitizer or performance commands. Do not run SwiftPM lanes concurrently. Capacity/timeout failure receipts must remain retained before any justified cleanup/retry.

## Public adoption and live HTTP

Follow the [independent consumer](../Examples/PublicConsumer/README.md) for outside-root resolution/build/run, and the [demo](../Examples/VaporServer/README.md) for executable discovery and real TCP. The later native documentation wave passed the outside-root Debug consumer and all seven executable documentation examples after improved capacity; earlier capacity refusals remain in historical receipts.

The demo is an engineering host with generated failure routes and a 16 KiB transport limit. Its exact routes are `/exact`, `POST /echo` and `POST /validated`; `/health` returns plain `ok`. A product admitted by `/validated` needs string `name`, nonnegative numeric `price` and no additional properties. Host middleware redacts failures and keeps syntax, schema, resource and transport categories distinct.

## Documentation checks

```sh
python3 Scripts/check_public_docs.py
```

This is an offline source/navigation check only. [Documentation tooling](DocumentationTooling.md) explains the passed native DocC/example/local-site lanes and reproduction. Public deployment, release metadata and the other RC1 platform/safety gates remain separate.
