# Kit — Unmatched cash / open AR visibility

**Process slug:** `unmatched-cash-visibility`  
**Domain:** `o2c`  
**Status:** **Draft**  
**Path default:** B  
**Owner:** dm-o2c  
**Reference:** docs/free-csv-drop.md

**Companion templates:** [Discovery](./ocfo-discovery-output-format.md) · [Handoff](./ocfo-handoff-package-template.md) · [Value capture](./ocfo-value-capture-checkpoint.md)

## 1. Kit intent

Free visibility wedge from unmatched payments + open AR CSVs.

| Item | Default |
| --- | --- |
| MVP control | No unattended SoR write-back |
| Maturity | Free CSV drop live |
| Sell as packaged? | Soft — disclose gaps until Ready |

## 2. Discovery pre-fill

### Process stages (starter)
1. Upload unmatched payments CSV
2. Upload open AR CSV
3. Generate visibility report
4. Optional handoff to cash-app kit

### Join keys
`payment_id`, `invoice_id`, `customer_id`, `amount`, `date`

### Assumption tests
| # | Assumption | Test |
| --- | --- | --- |
| 1 | CSV templates map to client exports | One dry-run upload |
| 2 | Report actionable for AR lead | 15-min review session |

### Metrics starter
Unmatched $ visible; # cases; conversion to paid kit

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

`o2c` `unmatched-cash-visibility` `ocfo` `kit` `draft`
