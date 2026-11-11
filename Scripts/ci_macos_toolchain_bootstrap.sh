#!/usr/bin/env bash
# Disabled clean-runner preparation; never installs onto the maintainer's Mac.
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true && test "${RUNNER_OS:-}" = macOS
evidence_dir=".qualification/V1/CI-BOOTSTRAP"
mkdir -p "$evidence_dir"
exec > "$evidence_dir/bootstrap.log" 2>&1
package="$(mktemp "${RUNNER_TEMP:?}/jsonvapor-swift-6.4.0-XXXXXX.pkg")"
trap 'rm -f "$package"' EXIT
curl --fail --silent --show-error --location --proto '=https' --tlsv1.2 --retry 2 \
  --output "$package" \
  https://download.swift.org/swift-6.4.0-release/xcode/swift-6.4.0-RELEASE/swift-6.4.0-RELEASE-osx.pkg
printf '%s  %s\n' '8fd03185b98fe27f54a54631c2449decf75d5b466ce8e34abbd414141063c6aa' "$package" | shasum -a 256 -c -
pkgutil --check-signature "$package" > "$evidence_dir/installer-signature.txt"
grep -F 'Status: signed by a developer certificate issued by Apple for distribution' "$evidence_dir/installer-signature.txt"
grep -F 'Notarization: trusted by the Apple notary service' "$evidence_dir/installer-signature.txt"
grep -F 'Developer ID Installer: Swift Open Source (V9AUD2URP3)' "$evidence_dir/installer-signature.txt"
installer -target CurrentUserHomeDirectory -pkg "$package"
toolchain="$HOME/Library/Developer/Toolchains/swift-6.4.0-RELEASE.xctoolchain/usr/bin"
printf '%s  %s\n' '79ae5c26645489fb783ae980f0f1bdae810f90fb180c9ac39808807b65e9fd69' "$toolchain/swift" | shasum -a 256 -c -
printf '%s  %s\n' 'dcfa941b8ffec3aa150e016db96581b6856c69c0ba8a8d843f4bc8224bd238a3' "$toolchain/swift-package" | shasum -a 256 -c -
shasum -a 256 "$toolchain/swift" "$toolchain/swift-package" > "$evidence_dir/installed-binaries.sha256.txt"
