# Kit registry — Finance AI Deployment Manager

**Canonical machine registry:** [`finance_ops/practice/kit_registry.yaml`](../../finance_ops/practice/kit_registry.yaml)  
**Spec:** [SPEC.md](./SPEC.md)

## Maturity

| Status | Meaning | Packaged sell? |
| --- | --- | --- |
| Ready | Live-engagement usable | Yes |
| Draft | Pre-fills + partial reference | Soft — disclose gaps |
| Stub | Tagging only | No |

**Promotion:** Stub → Draft (pre-fills) · Draft → Ready (one real reuse + harvest).

**Count:** 29 kits

## A. Meta / spine (5)

| Slug | Name | Status | Path | Doc |
| --- | --- | --- | --- | --- |
| `discovery-output` | Discovery output format | Ready | spine | [ocfo-discovery-output-format.md](./ocfo-discovery-output-format.md) |
| `handoff-package` | DM → FDE / Enablement handoff | Ready | spine | [ocfo-handoff-package-template.md](./ocfo-handoff-package-template.md) |
| `value-capture` | Value-capture checkpoint | Ready | spine | [ocfo-value-capture-checkpoint.md](./ocfo-value-capture-checkpoint.md) |
| `internal-ops-mirror` | Internal ops mirror | Ready | spine | [ocfo-internal-ops-mirror.md](./ocfo-internal-ops-mirror.md) |
| `kit-registry` | Kit registry & maturity model | Ready | spine | [kit-registry.md](./kit-registry.md) |

## B. O2C process kits (8)

| Slug | Name | Status | Path | Doc |
| --- | --- | --- | --- | --- |
| `cash-app-exceptions` | Cash-application exceptions | Ready | A | [ocfo-kit-cash-app-exceptions.md](./ocfo-kit-cash-app-exceptions.md) |
| `portal-remittance-exceptions` | Portal / remittance exceptions | Draft | A | [ocfo-kit-portal-remittance-exceptions.md](./ocfo-kit-portal-remittance-exceptions.md) |
| `revenue-leakage-sold-vs-invoiced` | Sold vs invoiced leakage | Draft | B | [ocfo-kit-revenue-leakage-sold-vs-invoiced.md](./ocfo-kit-revenue-leakage-sold-vs-invoiced.md) |
| `ar-exception-queue` | AR exception queue (triage + HITL) | Draft | A | [ocfo-kit-ar-exception-queue.md](./ocfo-kit-ar-exception-queue.md) |
| `unmatched-cash-visibility` | Unmatched cash / open AR visibility | Draft | B | [ocfo-kit-unmatched-cash-visibility.md](./ocfo-kit-unmatched-cash-visibility.md) |
| `collections-coaching` | Collections coaching | Stub | B | [ocfo-kit-collections-coaching.md](./ocfo-kit-collections-coaching.md) |
| `dispute-packets` | Dispute / deduction packets | Stub | A | [ocfo-kit-dispute-packets.md](./ocfo-kit-dispute-packets.md) |
| `credit-memo-exceptions` | Credit memo / short-pay exceptions | Stub | A | [ocfo-kit-credit-memo-exceptions.md](./ocfo-kit-credit-memo-exceptions.md) |

## C. Close / R2R kits (5)

| Slug | Name | Status | Path | Doc |
| --- | --- | --- | --- | --- |
| `close-checklist-exceptions` | Close checklist exceptions | Stub | B | [ocfo-kit-close-checklist-exceptions.md](./ocfo-kit-close-checklist-exceptions.md) |
| `reconcile-flux-explain` | Account reconcile / flux explain | Stub | A | [ocfo-kit-reconcile-flux-explain.md](./ocfo-kit-reconcile-flux-explain.md) |
| `journal-entry-assist` | Journal entry assist (cite + gate) | Stub | A | [ocfo-kit-journal-entry-assist.md](./ocfo-kit-journal-entry-assist.md) |
| `intercompany-exceptions` | Intercompany exceptions | Stub | A | [ocfo-kit-intercompany-exceptions.md](./ocfo-kit-intercompany-exceptions.md) |
| `accrual-cutoff-assist` | Accrual / cutoff assist | Stub | B | [ocfo-kit-accrual-cutoff-assist.md](./ocfo-kit-accrual-cutoff-assist.md) |

## D. P2P kits (5)

| Slug | Name | Status | Path | Doc |
| --- | --- | --- | --- | --- |
| `ap-invoice-exceptions` | AP invoice exceptions | Stub | A | [ocfo-kit-ap-invoice-exceptions.md](./ocfo-kit-ap-invoice-exceptions.md) |
| `three-way-match-exceptions` | 3-way match exceptions | Stub | A | [ocfo-kit-three-way-match-exceptions.md](./ocfo-kit-three-way-match-exceptions.md) |
| `vendor-master-exceptions` | Vendor master exceptions | Stub | B | [ocfo-kit-vendor-master-exceptions.md](./ocfo-kit-vendor-master-exceptions.md) |
| `payment-run-exceptions` | Payment run exceptions | Stub | A | [ocfo-kit-payment-run-exceptions.md](./ocfo-kit-payment-run-exceptions.md) |
| `duplicate-invoice-detection` | Duplicate invoice detection | Stub | B | [ocfo-kit-duplicate-invoice-detection.md](./ocfo-kit-duplicate-invoice-detection.md) |

## E. Platform kits (6)

| Slug | Name | Status | Path | Doc |
| --- | --- | --- | --- | --- |
| `policy-rag-controls` | Policy RAG + controls pack | Draft | platform | [ocfo-kit-policy-rag-controls.md](./ocfo-kit-policy-rag-controls.md) |
| `hitl-approval-lane` | HITL approval lane (Slack / stub) | Ready | platform | [ocfo-kit-hitl-approval-lane.md](./ocfo-kit-hitl-approval-lane.md) |
| `evidence-audit-pack` | Evidence / audit pack | Ready | platform | [ocfo-kit-evidence-audit-pack.md](./ocfo-kit-evidence-audit-pack.md) |
| `gui-connector-no-api` | GUI connector (no-API unlock) | Draft | A | [ocfo-kit-gui-connector-no-api.md](./ocfo-kit-gui-connector-no-api.md) |
| `eval-golden-set` | Eval / golden-set ladder | Ready | platform | [ocfo-kit-eval-golden-set.md](./ocfo-kit-eval-golden-set.md) |
| `mcp-readonly-surface` | Read-only MCP surface | Ready | platform | [ocfo-kit-mcp-readonly-surface.md](./ocfo-kit-mcp-readonly-surface.md) |

## Opportunity tagging

Every pre-sales opportunity and won engagement records one **primary** kit slug and optional adjacent slugs.
Stub slugs are allowed for tagging; they must not appear as the sold packaged scope without promotion.
