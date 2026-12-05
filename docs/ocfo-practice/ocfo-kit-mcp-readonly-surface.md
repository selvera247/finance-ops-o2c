# Kit — Read-only MCP surface

**Process slug:** `mcp-readonly-surface`  
**Domain:** `platform`  
**Status:** **Ready**  
**Path default:** platform (compose into process kits)  
**Owner:** platform  
**Reference:** docs/mcp.md

## Intent

Read-only MCP for discovery/debug without apply tools.

## How to compose

1. Process kit declares need for this capability.  
2. Handoff lists evidence / HITL / eval / MCP requirements.  
3. FDE wires runtime; DM verifies control story in discovery § controls.

## Default controls

- Fail closed on unknown actors / agents where applicable  
- Cite `evidence_id` on material actions  
- No payment/approval mutators on read-only surfaces  

## Pattern tags

`platform` `mcp-readonly-surface` `ocfo` `kit`
