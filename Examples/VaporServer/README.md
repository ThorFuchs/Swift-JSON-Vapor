# Vapor qualification demo

This separate executable uses the exact root product with its own genuine lock, Swift-JSON **1.7.0**, Vapor **5.0.0-beta.4** and macOS **27**. The [RC1 handshake](../../Documentation/Release/RC1/SWIFT_JSON_HANDSHAKE.md) records its fresh Mac build and 60 real TCP witnesses. Linux, sanitizer and throughput results remain separate and unqualified.

## Build and discover the executable

Run from the repository root. Select a profile matching the actual host; the following uses the approved Mac roles. Use a fresh wave/labels for a later attempt and preserve failed receipts. These commands are reproduction instructions, not newly executed evidence.

```sh
python3 Scripts/qualify.py --wave RC1-Demo --profile Documentation/Release/RC1/MACOS_PROFILE.json --label demo-resolve --lane demo --package Examples/VaporServer --min-free-bytes 3000000000 --disk-floor-bytes 1500000000 -- swift package resolve
python3 Scripts/qualify.py --wave RC1-Demo --profile Documentation/Release/RC1/MACOS_PROFILE.json --label demo-build --lane demo --package Examples/VaporServer --timeout 1800 --min-free-bytes 3000000000 --disk-floor-bytes 1500000000 -- swift build -c debug -j 2 -Xswiftc -j2 -Xswiftc -gnone -Xcc -g0 --disable-index-store --force-resolved-versions
python3 Scripts/qualify.py --wave RC1-Demo --profile Documentation/Release/RC1/MACOS_PROFILE.json --label demo-bin --lane demo --package Examples/VaporServer -- swift build -c debug --show-bin-path --force-resolved-versions
python3 Scripts/discover_executable.py --query-receipt .qualification/RC1-Demo/demo-bin.json --build-receipt .qualification/RC1-Demo/demo-build.json --product VaporJSONExample --output .qualification/RC1-Demo/demo-binary.json
```

Use the actual path from the discovery record; do not hardcode a Mac build layout on Linux. The following invokes the HTTP harness with all required explicit paths and keeps its command under the recorder:

```python
from pathlib import Path
import json
import subprocess
import sys

root = Path.cwd()
evidence = root / '.qualification/RC1-Demo'
discovery = evidence / 'demo-binary.json'
binary = json.loads(discovery.read_text())['binary']
subprocess.run([
    sys.executable, 'Scripts/qualify.py', '--wave', 'RC1-Demo',
    '--profile', 'Documentation/Release/RC1/MACOS_PROFILE.json',
    '--label', 'demo-http', '--lane', 'demo', '--package', 'Examples/VaporServer',
    '--timeout', '180', '--disk-floor-bytes', '1500000000', '--',
    sys.executable, str(root / 'Scripts/http_witness.py'),
    '--binary', binary, '--output', str(evidence / 'HTTP'),
    '--source-root', str(root), '--discovery-receipt', str(discovery),
], check=True)
```

The harness starts/stops its owned demo process on an ephemeral localhost port and uses a temporary working directory outside the repository. It verifies exact values, framing, safe failures/logs, 16 concurrent echo successes plus an independent failure, per-call context, cancellation checkpoints, transport terminality and healthy recovery. It produces command, source/binary identity, HTTP and server-log receipts.

## Inspect the host policy

For manual inspection, run the discovered binary with optional `JSONVAPOR_PORT=8080`. `/health` returns plain `ok`. `/exact`, `POST /echo` and `POST /validated` exercise exact JSON. The product schema requires string `name`, nonnegative numeric `price` and no extra properties. Mathematical values and scalar key identity are preserved; number spelling can normalize.

The demo sets a 16 KiB body-collection limit. Fixed/redacted host middleware maps syntax to 400, client body/parser-input budget to 413, completed schema invalidity to 422 and operational schema/model/configuration/output failures to server errors. The library continues propagating typed failures. The [historical error contract](../../Documentation/Qualification/V0_5/ERROR_POLICY.md) and current handshake separate host choices from executed source identities.

Pinned HTTP/1.1 cancellation produced empty 500 plus connection-close instead of the handler's intended 503. Truncated input closed without response bytes and was classified as transport failure. No successful JSON was published; these observations establish neither HTTP/2/3 behavior nor general client-disconnect cancellation. This is an engineering qualification host with generated failure routes, not a production deployment template.
