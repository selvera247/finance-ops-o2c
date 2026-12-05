# Kit — Evidence / audit pack

**Process slug:** `evidence-audit-pack`  
**Domain:** `platform`  
**Status:** **Ready**  
**Path default:** platform (compose into process kits)  
**Owner:** platform  
**Reference:** .evidence + audit_bq

## Intent

evidence_id records for material tool calls and reviews.

## How to compose

1. Process kit declares need for this capability.  
2. Handoff lists evidence / HITL / eval / MCP requirements.  
3. FDE wires runtime; DM verifies control story in discovery § controls.

## Default controls

- Fail closed on unknown actors / agents where applicable  
- Cite `evidence_id` on material actions  
- No payment/approval mutators on read-only surfaces  

## Pattern tags

`platform` `evidence-audit-pack` `ocfo` `kit`
