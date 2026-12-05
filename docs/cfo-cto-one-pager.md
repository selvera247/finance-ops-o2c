# Finance AI Deployment Manager — CFO / CTO one-pager

**Audience:** CFO (control & risk) · CTO / Head of Data (architecture) · Pursuit / OCFO sponsors  
**Status:** Practice OS spec + kit registry live · flagship kit = cash-app exceptions  
**Date:** 2026-12-04  
**Live API (reference build):** https://finance-ops-301858971164.us-central1.run.app/docs  
**Spec:** [ocfo-practice/SPEC.md](ocfo-practice/SPEC.md) · **Kits:** [ocfo-practice/kit-registry.md](ocfo-practice/kit-registry.md)

---

## 60-second talk track

> “We don’t sell another finance dashboard seat. We deploy an **AI Deployment Manager OS for Finance**: structured discovery, gated handoff, and measured pilots across OCFO. **Cash-application exceptions** is the flagship kit — evidence-backed propose + human gate, charge for resolved work. Close and P2P reuse the same spine and controls as kits mature.”

---

## The problem (30 seconds)

Pre-sales and post-win work both stall the same way: unstructured discovery, fuzzy scope, weak handoffs, and “AI demos” that cannot survive controls. The gap is a **governed engagement OS** plus reusable process kits — not a chatbot on PDFs.

## What we operate

| Layer | Live today |
| --- | --- |
| Practice OS | Discovery → gate → handoff → value checkpoint · kit registry (Ready/Draft/Stub) |
| Flagship kit | Cash-app exceptions (Copilot workbench, Spike A/B, AR queue) |
| Engagement agents | discovery · controls · handoff · value (draft packs; humans gate) |
| Data plane | DuckDB · BigQuery mode · `ar_exceptions` + `sku_meter_events` |
| Portal unlock | Playwright mock bank + CSV drop zones |
| O2C reference agents | ADK coordinator + invoice / payments / contracts / reconciliation |
| Governance | `evidence_id` · write-offs → `needs_review` · Slack HITL · policy-as-code |
| Cloud | **Cloud Run** FastAPI · read-only MCP |

## Architecture (one picture)

```text
Opportunity / won deal
        → kit slug (registry)
        → discovery pack → go/revise gate → handoff (Path A FDE | Path B Enablement)
        → kit instantiate → Checkpoint 0 → pilot → value checkpoint → pattern harvest

Flagship reference (cash-app):
ERP/portal/HubSpot → triage → evidence + hypothesis → human decision → guidance / HITL apply
```

## CFO answers

| Question | Answer |
| --- | --- |
| Can it silently move money? | **No.** Default is no unattended SoR write-back; Copilot `auto_allow_max=0`. |
| What do we charge for? | Deployed outcomes (e.g. resolved exceptions) and delivery — not seats. Visibility wedges can be free. |
| Audit trail? | Yes — evidence records, HITL approvals, meter events on resolve paths. |
| Who owns the decision? | Human for material finance actions; agents draft and cite. |
| Close / P2P ready? | Tagged as Stub kits until first discovery reuse; spine is ready now. |

## CTO answers

| Question | Answer |
| --- | --- |
| Why not “just an LLM”? | Tools on a data plane; kit registry; RBAC; engagement + domain agents. |
| How do kits relate to code? | Ready kits map to reference builds; Draft/Stub are practice assets until promoted. |
| No API on the bank/portal? | Fallback: API → warehouse → Playwright GUI extract. |
| Production path? | Cloud Run live; BigQuery mode + Slack + Terraform. |
| Regressions? | CI: unit + trajectory dry-run; breaker reset between tests. |

## Ask / next conversation

1. Pre-sales: which OCFO workflow is primary — tag a kit slug and run discovery.  
2. Post-win: freeze handoff + Checkpoint 0 before build claims.  
3. Pilot design: buyer, exception volume, HITL SLA, Path A vs B.

---

*Practice: [ocfo-practice/](ocfo-practice/) · Reference product bet: [ar-exception-queue.md](ar-exception-queue.md)*
