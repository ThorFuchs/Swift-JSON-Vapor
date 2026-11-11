# Isolated Content baseline check — 30 October 2026

**CONDITIONAL: graph resolved and Content Core Debug built; portable tests did not run.** The candidate freezes Content commit `1f4ce6c8fdc126c3598ee0ab21ac90063027cbe9` and changes its JSON revision only inside an ignored isolated snapshot. No sibling manifest, shipping pin or lock was changed.

The [genuine nine-pin lock](ContentCandidate/Package.resolved) and [checkout verification](GRAPH.json) select released Swift-JSON 1.7.0 at `8557badef562cf2f059e964c113d4a7f60ecbe6c`. The candidate also selected swift-collections 1.7.5 where the reference lock selected 1.7.3; this drift is disclosed and requires review/qualification. [Native Debug Core build](content-core-debug.json) exited 0. This is a build, not a test or complete Content qualification.

The independently prepared [portable package](Portable/Package.swift) resolved its own lock with the same nine states. Its [test admission](PORTABLE_TEST_ADMISSION.json) was refused before launch because the 6 GB reserve was unavailable; zero cases ran. A completed audit cache was reclaimed only after the earlier evidence index and both locks were verified; [cleanup](cleanup.json) preserves its scope and measured free bytes.

Next: when stable capacity supports the same guard, rerun the portable tests under a fresh receipt label, verify the public consumer, compare persistent/report behavior, and resolve the three-package graph with independently asserted JSON/Vapor identities. Review the NIO SSL and swift-collections selections. Rich exposure, Linux, sanitizers and CI remain separate open gates.
