# Additive interface decision proposal

Status: owner response/design ready; rich implementation and dependency migration blocked. No new production Swift declarations in this return.

Retain the LiquidVapor product, LiquidVaporRenderer.templates: LiquidVaporTemplates, the Encodable ViewRenderer witness and renderLiquid(_:context:) unchanged. Both current methods accept ordinary values. The existing compiled dictionary cannot preserve canonical siblings, so an exact bundle must not be represented by that property.

Carry forward R4 candidate names LiquidVaporExactTemplates and LiquidVaporExactRenderer within the same product. These names are proposals, not implemented types. The exact bundle would retain caller-ordered parsed entries plus one actual upstream LiquidTemplateRegistry, stored spelling/index and exact root lookup. Both root and every nested include/render use that registry. Resolve exact base then bounded suffix on genuine miss only; cancellation/capacity/host failures are terminal. No adapter-only strictness flag or replacement dictionary.

A separately named renderRich operation on that exact renderer is the proposed typed handler/service boundary. Its parameter must be the actual core-owned admitted rich environment. A compilable signature is intentionally withheld until that declaration exists; no invented RichEnvironment typealias, fake enum case, Encodable erasure, JSON bridge or LiquidObject downgrade is introduced. Ordinary Encodable conformance may remain on the exact renderer; the generic Vapor witness cannot transport rich wrappers.

Propose an additive0.2.0 feature line after explicit core API acceptance, exact immutable pin approval and new generated31-pin closure review. Do not select a moving main, publish a release or change Package.swift now. The core owner chooses its own version; these local merges establish no release ABI promise. Host closed-system-v1 extension selection stays separate from lax/strict/strict2 modes.

LV-006's current LiquidObject-only bridge is preserved in shipping source. Before implementing rich input, amend it explicitly to permit the reviewed core-owned typed environment on the separate route; retain LV-001 dependency direction, LV-003 one evaluator, LV-005 isolation and all existing ordinary conversion policies. No Content/JSON/Vapor dependency enters Liquid; no mandatory Content/JSON dependency enters LiquidVapor.
