# Spec — Wave 1 Agent-led loop (AIDM Motion A/B)

**Status:** Executable  
**Parent:** [SPEC.md](./SPEC.md) · [MOTIONS.md](./MOTIONS.md)  
**Audience:** AI Deployment Manager (internal)  
**Goal:** ADK chat is the default driver. You answer and gate; the agent leads next questions, coverage, and drafts.

---

## 1. Problem

Motion tools exist, but the default loop is CLI step-commands. That is assisted, not agent-led. Wave 1 closes the gap without building a cockpit UI or transcript ingest.

## 2. In scope

| Capability | Behavior |
| --- | --- |
| `engagement_session_brief` | Coverage %, domain gaps, top kits, suggested next process, whether rank/draft is allowed |
| Auto-advance | After each answer, return next prompt **or** next process via `advance_interview` |
| Thin-answer follow-ups | `suggest_follow_up` when answer lacks specificity; agent asks before moving on |
| Domain coverage policy | Cannot rank/draft discovery until each of o2c/close/p2p is started **or** explicitly skipped with reason |
| Soft autonomy | Agent may chain read/draft tools; **must not** set gates — only `propose_engagement_gate` |
| Discovery agent policy | Instructions + tools make ADK the primary Motion A loop |
| Eval | Deterministic simulation: agent-loop helpers complete multi-domain coverage without CLI process picking |

## 3. Out of scope (next steps — see §8)

- Transcript / notes ingest (Wave 2)  
- AIDM cockpit UI (Wave 3)  
- Autonomous gate decisions  
- Inventing baselines or $ metrics  

## 4. Acceptance criteria

- [x] Spec checked in and linked from MOTIONS + practice README  
- [x] `engagement_session_brief` returns coverage, gaps, recommendations snapshot, `next_action`  
- [x] `advance_interview` selects next process/question without caller naming a process when possible  
- [x] `suggest_follow_up` fires on thin answers; `record_interview_answer` surfaces follow-up + next  
- [x] `note_domain_skip` required for untouched domains before `may_rank` / `may_draft_discovery`  
- [x] `propose_engagement_gate` does not mutate gates; `set_engagement_gate` remains human path  
- [x] Discovery agent wired + RBAC updated  
- [x] Tests cover brief, advance, thin follow-up, domain policy, propose-vs-set gate  
- [x] CLI mirrors brief/advance for fallback  

## 5. Domain coverage policy

Domains: `o2c`, `close`, `p2p`.

A domain is **satisfied** if:

- ≥1 process has ≥1 recorded answer, **or**
- `domain_skips[domain_id]` exists with non-empty `reason`

`may_rank` / `may_draft_discovery` are true only when all three domains are satisfied.

## 6. Thin-answer heuristic (v1)

An answer is **thin** when any of:

- stripped length &lt; 40 characters  
- word count &lt; 8  
- only pain keywords without a system/owner/volume cue (erp, owner, %, hour, queue, slack, email, sap, netsuite, etc.)

Follow-up templates ask for owner, system, or volume — never invent them.

## 7. Soft autonomy rules

| Allowed without human | Requires human |
| --- | --- |
| next prompt / advance process | `set_engagement_gate` |
| rank kits / set primary (suggested) | Final packaged-sell commitment to client |
| draft discovery / handoff / checkpoint0 scaffolds | Go/revise, handoff accept, Checkpoint 0 freeze |
| propose_engagement_gate | Applying the gate decision |

## 8. Next steps (after Wave 1)

### Live coach (parallel track — Mac + local Whisper)
See [SPEC-live-coach-audio.md](./SPEC-live-coach-audio.md): BlackHole → local ASR → coach next-Q; Granola remains SoR. No live engagement writes.

### Wave 2 — Evidence ingest
1. `ingest_interview_notes(engagement_id, text)` → candidate answer map (prefer **Granola** export, not live ASR)  
2. DM confirm/reject before commit  
3. `draft_discovery_pack` v2 fills problem statement only from confirmed answers  
4. Optional transcript chunk ingest with citation offsets  

### Wave 3 — AIDM cockpit
1. Engagement list + coverage heatmap  
2. Interview pane (agent Q / your A)  
3. Artifacts + gate buttons  
4. Deep-link Ready kit demo (`/copilot`)  

### Practice hardening
1. Trajectory eval case: “Motion A agent-led coverage” in `evals/cases.yaml`  
2. Memory: promote engagement_id into episodic/long_term between sessions  
3. Promote first Close/P2P kit only after real discovery reuse (unchanged rule)  

---

## 9. Non-goals / anti-patterns

- Skipping Close/P2P silently because cash-app looks hot  
- Agent calling `set_engagement_gate` on its own initiative  
- Treating CLI as the happy path after Wave 1 lands  
