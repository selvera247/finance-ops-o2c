# Agentic OCFO motions (AIDM-only)

**Audience:** You as AI Deployment Manager — **not** customer self-serve.  
**Product:** Two agentic motions on the practice OS.  
**Runtime:** ADK engagement agents + motion tools + file-backed engagements under `.warehouse/engagements/`.

---

## Who does what

| Role | Does | Does not |
| --- | --- | --- |
| You (AIDM) | Run interviews, verify drafts, own go/revise / Path A/B | Hand customers the practice OS |
| Agents | Walk process catalog, capture notes, map kits, draft packs | Invent baselines or auto-approve scope |
| Customer | Answers interview questions; later uses pilot kit UX | Operate discovery/handoff templates |

---

## Motion A — Pre-sales (OCFO process interview)

**When:** Opportunity open; you need to understand their OCFO processes and pick a wedge.  
**Goal:** Interview across O2C / Close / P2P → ranked kit recommendations → draft discovery for primary wedge → go/revise ready.

```text
start_presales_engagement
  → list_interview_catalog (domains: o2c, close, p2p)
  → for each process: next_interview_prompt → record_interview_answer
  → rank_kit_recommendations
  → set_primary_kit
  → draft_discovery_pack
  → (optional) demo Ready kit / free wedge
  → human go/revise gate
```

**Agent routing:** `discovery_agent` leads; `controls_agent` for ACL/control questions; coordinator owns portal/demo tools if showing cash-app.

**CLI**

```bash
PYTHONPATH=. python scripts/run_ocfo_motion.py presales --client "Acme" --owner "CJ"
PYTHONPATH=. python scripts/run_ocfo_motion.py interview --engagement ENG-... --process cash-app
PYTHONPATH=. python scripts/run_ocfo_motion.py rank --engagement ENG-...
PYTHONPATH=. python scripts/run_ocfo_motion.py draft-discovery --engagement ENG-...
```

---

## Motion B — Post-SOW (kickoff / enable)

**When:** SOW signed; discovery frozen or attachable.  
**Goal:** Freeze handoff → Path A/B → Checkpoint 0 → build/enable start without rediscovery.

```text
start_postsow_engagement (or convert_presales)
  → attach_sow_metadata
  → require primary kit + frozen discovery (or draft then freeze)
  → draft_handoff_package (Path A | B | Hybrid)
  → open_checkpoint_0
  → human accepts handoff → FDE / Enablement executes
```

**Agent routing:** `handoff_agent` + `value_agent`; `controls_agent` re-checks gates.

**CLI**

```bash
PYTHONPATH=. python scripts/run_ocfo_motion.py postsow --client "Acme" --sow "SOW-123" --kit cash-app-exceptions
PYTHONPATH=. python scripts/run_ocfo_motion.py handoff --engagement ENG-... --path A
PYTHONPATH=. python scripts/run_ocfo_motion.py checkpoint0 --engagement ENG-...
```

---

## Engagement artifact layout

```text
.warehouse/engagements/ENG-xxxxxxxx.json
  motion: presales | postsow
  client, owner, status
  interview: { process_id → answers }
  kit_recommendations: [...]
  primary_kit, adjacent_kits
  discovery_draft, handoff_draft, checkpoint0_draft
  sow: { id, signed_at, ... }
```

Markdown exports (optional) land under `docs/ocfo-practice/engagements/` when you pass `--export`.

---

## Hard rules (agentic but gated)

1. Agents **draft**; you **gate** (go/revise, Path A/B, Checkpoint 0 freeze).  
2. Never invent volume, $, or baseline metrics.  
3. Default control: no unattended SoR write-back.  
4. Stub kits may be **recommended for tagging**; only Ready (or disclosed Draft) as packaged sell.  
5. Pre-sales interviews **all domains**; MVP scope is still **one primary workflow**.
