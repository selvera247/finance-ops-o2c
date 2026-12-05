# Kit — Eval / golden-set ladder

**Process slug:** `eval-golden-set`  
**Domain:** `platform`  
**Status:** **Ready**  
**Path default:** platform (compose into process kits)  
**Owner:** platform  
**Reference:** evals/

## Intent

Fixture + trajectory eval ladder for kit quality gates.

## How to compose

1. Process kit declares need for this capability.  
2. Handoff lists evidence / HITL / eval / MCP requirements.  
3. FDE wires runtime; DM verifies control story in discovery § controls.

## Default controls

- Fail closed on unknown actors / agents where applicable  
- Cite `evidence_id` on material actions  
- No payment/approval mutators on read-only surfaces  

## Pattern tags

`platform` `eval-golden-set` `ocfo` `kit`
