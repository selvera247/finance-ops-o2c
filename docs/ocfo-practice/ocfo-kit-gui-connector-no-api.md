# Kit — GUI connector (no-API unlock)

**Process slug:** `gui-connector-no-api`  
**Domain:** `platform`  
**Status:** **Draft**  
**Path default:** A  
**Owner:** platform  
**Reference:** gui_connectors

**Companion templates:** [Discovery](./ocfo-discovery-output-format.md) · [Handoff](./ocfo-handoff-package-template.md) · [Value capture](./ocfo-value-capture-checkpoint.md)

## 1. Kit intent

Playwright/CSV unlock when bank/portal APIs do not exist.

| Item | Default |
| --- | --- |
| MVP control | No unattended SoR write-back |
| Maturity | Demo proven |
| Sell as packaged? | Soft — disclose gaps until Ready |

## 2. Discovery pre-fill

### Process stages (starter)
1. Confirm no usable API
2. Map portal screens
3. Extract via Playwright or CSV drop
4. Land in warehouse with evidence
5. Fallback router + circuit breaker

### Join keys
`portal_id`, extract `evidence_id`, statement/remittance ids

### Assumption tests
| # | Assumption | Test |
| --- | --- | --- |
| 1 | Selector stability | 3 consecutive extracts |
| 2 | Fallback order correct | API miss → warehouse → GUI |

### Metrics starter
Extract success rate; manual minutes avoided; breaker trips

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

`platform` `gui-connector-no-api` `ocfo` `kit` `draft`
