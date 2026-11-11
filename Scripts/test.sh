#!/usr/bin/env bash
# Run the full package test suite; pass SwiftPM flags through unchanged.
set -euo pipefail
cd "$(dirname "$0")/.."
swift test "$@"
