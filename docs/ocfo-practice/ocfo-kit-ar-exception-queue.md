# Kit — AR exception queue (triage + HITL)

**Process slug:** `ar-exception-queue`  
**Domain:** `o2c`  
**Status:** **Draft**  
**Path default:** A  
**Owner:** dm-o2c  
**Reference:** finance_ops/ar_queue + /v1/ar/*

**Companion templates:** [Discovery](./ocfo-discovery-output-format.md) · [Handoff](./ocfo-handoff-package-template.md) · [Value capture](./ocfo-value-capture-checkpoint.md)

## 1. Kit intent

Feed → triage → HITL → resolve projection for AR exceptions.

| Item | Default |
| --- | --- |
| MVP control | No unattended SoR write-back |
| Maturity | MVP APIs live |
| Sell as packaged? | Soft — disclose gaps until Ready |

## 2. Discovery pre-fill

### Process stages (starter)
1. Ingest ERP/HubSpot/portal feed
2. Score / classify exceptions
3. Project into queue
4. HITL on material items
5. Resolve + meter SKU event

### Join keys
`exception_id`, `customer_id`, `payment_id`, `invoice_id`, `sku_code`

### Assumption tests
| # | Assumption | Test |
| --- | --- | --- |
| 1 | Feed freshness acceptable | Measure ingest lag |
| 2 | No auto-apply | Policy + audit sample |
| 3 | Queue metrics trusted | Reconcile matched $ to ERP sample |

### Metrics starter
Pending HITL; time-to-approve; resolved exceptions; matched $

## 3. Handoff pre-fill

**In scope:** Drafted journey for this slug; evidence + human gate  
**Out of scope:** Unattended write-back; unrelated OCFO workflows  
**Human gates:** Reviewer before any SoR mutation; DM on go/revise

## 4. Promotion to Ready

- [ ] One engagement reused this kit  
- [ ] Failure modes logged  
- [ ] Metric defs validated at Checkpoint 0/1  
- [ ] Practice lead promotes status in registry

## Pattern tags

`o2c` `ar-exception-queue` `ocfo` `kit` `draft`
