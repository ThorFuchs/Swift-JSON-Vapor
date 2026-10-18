# Lockfile status

The shipping root, Vapor-only reproducer, combined reproducer, example and benchmark have **no generated lockfile** in this return. Root/Vapor/combined resolution timed out; example and benchmark resolution were not started under the G0 stop rule.

`SRC/Swift-JSON-Vapor/Reproducers/GraphResolution/JSONOnly/Package.resolved` is the only actual SwiftPM-generated lockfile. It pins Swift-JSON 1.5.1 to `0dc4e1991e8320edcbc666d4f5bac1b13e181b01`. Its digest is in `REPO_STATE.json` and the source/outer SHA-256 manifests. It cannot stand in for the shipping integration lockfile.

The missing root lockfile is an explicit unmet return requirement and a HOLD blocker. No synthetic `Package.resolved`, hand-selected transitive pin set, local package override or stub API was substituted.
