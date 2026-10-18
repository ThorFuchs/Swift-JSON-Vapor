# Error/status policy — required behavior, not an HTTP pass

The supplied host example catches only parsing `JSONFailure` categories: syntax becomes a fixed 400 reason, resource exhaustion a fixed 413 reason; other categories propagate. Schema semantic invalidity becomes a fixed 422 reason. Typed conversion, configuration, schema compilation/evaluation, cancellation and transport errors remain distinct exceptions. No catch-all mapping was introduced.

These source-level intentions have not been executed through Vapor. Default middleware logging, schema operational errors, collection limits, Content-Length, bad encoding, output exhaustion, cancellation terminality and simultaneous request isolation remain unqualified. No production-confidentiality or deployment-safety claim is made. Do not expose arbitrary diagnostics or log raw rejected documents or secret headers while completing G3.

Exact Data-to-JSON and JSON-to-response paths still avoid Foundation generic object conversion. Codable remains an explicitly requested model projection that can narrow integers, floating-point values or scalar key identity. Each parser, writer, model conversion, schema admission/compilation/evaluation and Vapor body collection has its own policy/meter and may materialize data. There is no verified aggregate CPU/RSS/wall-clock budget. All essential adverse cases in ACCEPTANCE.md remain not-run.

No parser rejection was observed in this qualification run because the dependency resolver never admitted an adapter build. The G0 resolver timeout is an operational qualification blocker, not an HTTP 400/413/422 result.
