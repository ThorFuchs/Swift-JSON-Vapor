# Reproducible benchmark inputs

`UPSTREAM.json` lists the three original `miloyip/nativejson-benchmark` files, their immutable upstream commit and official Git blob SHA-1 values. Large fixture bytes are deliberately not included in this scaffold. Running `python3 Tools/Benchmarks/Scripts/fetch_fixtures.py` downloads and verifies them, then writes the SHA-256 receipt `VERIFIED.json`. The 0.6.0 swift-yyjson benchmark peer is **not a runtime dependency**.

Do not edit benchmark inputs, introduce nonstandard JSON5 mode, or replace adversarial cases with silently corrected documents. A fixture whose parser paths disagree semantically is classified incompatible rather than measured as if equivalent.
