# Kit — Policy RAG + controls pack

**Process slug:** `policy-rag-controls`  
**Domain:** `platform`  
**Status:** **Draft**  
**Path default:** platform  
**Owner:** platform  
**Reference:** search_policies + governance

**Companion templates:** [Discovery](./ocfo-discovery-output-format.md) · [Handoff](./ocfo-handoff-package-template.md) · [Value capture](./ocfo-value-capture-checkpoint.md)

## 1. Kit intent

Policy retrieval + governance narrative for any process kit.

| Item | Default |
| --- | --- |
| MVP control | No unattended SoR write-back |
| Maturity | Runtime exists |
| Sell as packaged? | Soft — disclose gaps until Ready |

## 2. Discovery pre-fill

### Process stages (starter)
1. Identify policy corpus
2. Index / load policies
3. Retrieve on exception
4. Cite policy in recommendation

### Join keys
`policy_id`, `evidence_id`, workflow slug

### Assumption tests
| # | Assumption | Test |
| --- | --- | --- |
| 1 | Policies current | Owner sign-off date |
| 2 | Citations land in reviewer UX | 3 walkthroughs |

### Metrics starter
Citation rate; policy miss rate; reviewer trust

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

`platform` `policy-rag-controls` `ocfo` `kit` `draft`
