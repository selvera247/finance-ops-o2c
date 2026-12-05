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
**Wave 1:** Agent-led loop — see [SPEC-agent-led-loop.md](./SPEC-agent-led-loop.md). Prefer ADK chat; CLI is fallback.  
**Live coach (optional during calls):** [SPEC-live-coach-audio.md](./SPEC-live-coach-audio.md) — Mac + local Whisper whispers next Q; Granola stays system of record.

```text
start_presales_engagement
  → engagement_session_brief / advance_interview   # agent asks next question
  → record_interview_answer → follow_up OR auto-advance
  → cover o2c + close + p2p OR note_domain_skip(reason)
  → rank_kit_recommendations → set_primary_kit → draft_discovery_pack
  → propose_engagement_gate(go_revise) → human set_engagement_gate
  → (optional) demo Ready kit / free wedge
```

**Agent routing:** `discovery_agent` leads the loop; `controls_agent` applies gates only when you confirm; coordinator owns portal/demo tools if showing cash-app.

**CLI (fallback)**

```bash
PYTHONPATH=. python scripts/run_ocfo_motion.py presales --client "Acme" --owner "CJ"
PYTHONPATH=. python scripts/run_ocfo_motion.py brief --engagement ENG-...
PYTHONPATH=. python scripts/run_ocfo_motion.py advance --engagement ENG-...
PYTHONPATH=. python scripts/run_ocfo_motion.py interview --engagement ENG-... --answer "..."
PYTHONPATH=. python scripts/run_ocfo_motion.py skip-domain --engagement ENG-... --domain close --reason "..."
PYTHONPATH=. python scripts/run_ocfo_motion.py rank --engagement ENG-...
PYTHONPATH=. python scripts/run_ocfo_motion.py draft-discovery --engagement ENG-...
PYTHONPATH=. python scripts/run_ocfo_motion.py propose-gate --engagement ENG-... --gate go_revise --decision go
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
