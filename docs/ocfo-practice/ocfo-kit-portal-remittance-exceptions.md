# Kit — Portal / remittance exceptions

**Process slug:** `portal-remittance-exceptions`  
**Domain:** `o2c`  
**Status:** **Draft**  
**Path default:** A  
**Owner:** dm-o2c  
**Reference:** data/spike_b + portal tools

**Companion templates:** [Discovery](./ocfo-discovery-output-format.md) · [Handoff](./ocfo-handoff-package-template.md) · [Value capture](./ocfo-value-capture-checkpoint.md)

## 1. Kit intent

Classify and review portal remittance exceptions under HITL.

| Item | Default |
| --- | --- |
| MVP control | No unattended SoR write-back |
| Maturity | Spike B reference |
| Sell as packaged? | Soft — disclose gaps until Ready |

## 2. Discovery pre-fill

### Process stages (starter)
1. Portal remittance / claim extract lands
2. Classify exception type
3. Gather supporting remittance evidence
4. Propose next action / match hypothesis
5. HITL review
6. Resolve or escalate

### Join keys
`portal_id`, `claim_id` / `remittance_id`, `customer_id`, `amount`, `date`

### Assumption tests
| # | Assumption | Test |
| --- | --- | --- |
| 1 | Portal extract volume is material | Sample 2 weeks of portal exceptions |
| 2 | Classification labels stable | Blind re-label 20 cases |
| 3 | HITL resume path works | Spike B walkthrough + approval |

### Metrics starter
Classification accuracy; time-to-HITL; % resolved without rework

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

`o2c` `portal-remittance-exceptions` `ocfo` `kit` `draft`
