# Kit — Sold vs invoiced leakage

**Process slug:** `revenue-leakage-sold-vs-invoiced`  
**Domain:** `o2c`  
**Status:** **Draft**  
**Path default:** B  
**Owner:** dm-o2c  
**Reference:** docs/free-leakage-share-pack.md

**Companion templates:** [Discovery](./ocfo-discovery-output-format.md) · [Handoff](./ocfo-handoff-package-template.md) · [Value capture](./ocfo-value-capture-checkpoint.md)

## 1. Kit intent

Surface CRM closed-won vs invoiced gaps; resolve path optional.

| Item | Default |
| --- | --- |
| MVP control | No unattended SoR write-back |
| Maturity | Free wedge live |
| Sell as packaged? | Soft — disclose gaps until Ready |

## 2. Discovery pre-fill

### Process stages (starter)
1. Export closed-won / sold
2. Export open / invoiced AR
3. Join on customer (and deal if available)
4. Surface leakage $ by customer
5. Human triage resolve vs ignore

### Join keys
`customer_id`, `deal_id` (optional), `sold`, `invoiced`, `company_name`

### Assumption tests
| # | Assumption | Test |
| --- | --- | --- |
| 1 | Join keys reliable | Match rate on sample exports |
| 2 | Leakage not all timing noise | Age gaps > billing cycle |
| 3 | Sponsor cares about $ threshold | Agree minimum leakage $ |

### Metrics starter
Leakage $ surfaced; % investigated; $ recovered / invoiced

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

`o2c` `revenue-leakage-sold-vs-invoiced` `ocfo` `kit` `draft`
