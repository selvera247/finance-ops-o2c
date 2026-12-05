# Spec — Finance AI Deployment Manager OS

**Status:** Executable MVP  
**Product:** AI Deployment Manager for Finance (OCFO practice OS)  
**Repo role:** Practice spine + kit library + engagement agents; O2C cash-app remains the flagship **reference kit**, not the product ceiling.  
**Audience:** Deployment Managers, FDEs, Enablement, practice lead

---

## 1. Problem

Pre-sales OCFO opportunities and won deals both need the same discipline: structured discovery, gated scope, clean handoff, measured value, and reusable kits. Today that lives as Markdown templates plus an O2C-shaped runtime. Without a productized OS, every engagement re-discovers process and every adjacent workflow looks like a greenfield build.

## 2. Product thesis

Sell and operate an **engagement OS**, not an O2C chatbot:

```
Discover → Gate → Handoff → Build/Enable → Pilot → Value checkpoint → Pattern extract → Kit update
```

- **Pre-sales:** open engagement → tag kit slug(s) → fill discovery → assumption tests → go/revise → optional demo of Ready kit / free wedge.  
- **Post-win:** freeze discovery → handoff → Path A (FDE) or Path B (Enablement) → instantiate kit → Checkpoint 0 → pilot → harvest.

Human judgment owns prioritization, controls, and material finance actions. Default control: **no unattended system-of-record write-back**.

## 3. In scope (this MVP)

| Workstream | Deliverable |
| --- | --- |
| Spec | This document |
| Kit registry | Human (`kit-registry.md`) + machine (`finance_ops/practice/kit_registry.yaml`) |
| Meta spine | Discovery, handoff, value-capture, internal ops (existing) linked from registry |
| Process kits | Full library: Ready / Draft / Stub docs under `docs/ocfo-practice/` |
| Flagship packaging | Cash-app kit: pre-sales demo + post-win kickoff runbooks |
| Positioning | Practice README + CFO/CTO one-pager + architecture topology update |
| Engagement agents | `discovery_agent`, `controls_agent`, `handoff_agent`, `value_agent` under coordinator |
| Practice tools | `list_kits`, `get_kit`, `list_engagement_spine` (read-only) |
| Governance | Registry + RBAC entries for engagement agents |
| Tests | Kit registry load + RBAC allow/deny + agent import smoke |

## 4. Out of scope (this MVP)

- Full engagement workspace UI / CRM integration  
- Auto-filling client discovery from transcripts in production  
- Building Close/P2P reference runtimes  
- Renaming the git repo or retiring O2C Copilot  
- Changing Copilot money-movement policy (`auto_allow_max` stays 0)  
- Billing / SKU metering for Deployment Manager seats  

## 5. Kit maturity model

| Status | Meaning | May sell as packaged? |
| --- | --- | --- |
| **Ready** | Usable in live engagements; pre-fills + controls + metrics; reference path known | Yes |
| **Draft** | Pre-fills + partial reference/wedge; needs first real reuse | Soft — with explicit gaps |
| **Stub** | Slug + intent for opportunity tagging only | No |

**Promotion rules**

1. Stub → Draft: discovery pre-fills (stages, join keys, assumption tests, metrics, path default).  
2. Draft → Ready: one real engagement reuse + pattern harvest notes.  
3. Prefer one deep Ready kit over many shallow Drafts.

## 6. Kit library (canonical)

See [kit-registry.md](./kit-registry.md). Domains:

- **Meta / spine** — engagement OS templates  
- **O2C** — cash-app flagship + adjacent wedges  
- **Close / R2R** — stubs for tagging  
- **P2P** — stubs for tagging  
- **Platform** — reusable control/runtime capabilities composed into process kits  

## 7. Agent topology (engagement layer)

```
finance_ops_coordinator
├── discovery_agent      # draft discovery packs; kit fit; assumption tests
├── controls_agent       # gates, evidence, HITL, policy / RBAC narrative
├── handoff_agent        # Path A/B; acceptance criteria; freeze handoff
├── value_agent          # Checkpoint 0/1/2; scale/revise/stop
├── invoice_agent        # (existing O2C reference)
├── payments_agent
├── contracts_agent
└── reconciliation_agent
```

Engagement agents are **draft assistants**. They must not invent client baselines, skip ACL/security language, or recommend unattended SoR writes. O2C specialists remain for the cash-app reference build.

## 8. Operating routes

### Pre-sales / discovery

1. Open engagement ID → candidate kit slug(s) via registry  
2. Fill [discovery output](./ocfo-discovery-output-format.md)  
3. Run kit assumption tests  
4. Go / revise gate  
5. Demo Ready kit or free wedge when it fits  

### Won deal / kickoff

1. Freeze discovery → [handoff package](./ocfo-handoff-package-template.md)  
2. Choose Path A or Path B  
3. Instantiate kit defaults + client edits  
4. [Checkpoint 0](./ocfo-value-capture-checkpoint.md) before pilot claims  
5. Pattern harvest → kit update or explicit no-new-pattern  

## 9. Acceptance criteria (MVP done)

- [x] `SPEC.md` merged and linked from practice README  
- [x] `kit-registry.md` + `kit_registry.yaml` list every kit with slug, domain, status, path, doc link  
- [x] Every Stub/Draft/Ready kit has a doc (thin stubs OK)  
- [x] Cash-app kit includes pre-sales demo + post-win kickoff sections  
- [x] One-pager and practice README use Deployment Manager framing  
- [x] Four engagement agents importable and registered in ADK coordinator `sub_agents`  
- [x] RBAC + agent registry include engagement agents; practice tools read-only  
- [x] Tests cover registry load, `get_kit` / `list_kits`, and engagement RBAC  
- [x] Architecture doc shows dual topology (engagement + O2C reference)

## 10. Non-goals / anti-patterns

- Selling Stub kits as packaged delivery  
- Collapsing AI quality, user value, and business impact into one vanity metric  
- Claiming value without Checkpoint 0  
- Coordinator or engagement agents calling payment/approval mutators  

## 11. Agentic motions (v1.1)

See [MOTIONS.md](./MOTIONS.md).

| Motion | When | Agentic flow |
| --- | --- | --- |
| **A Pre-sales** | Opportunity | Interview catalog (o2c/close/p2p) → rank kits → primary kit → discovery draft → go/revise |
| **B Post-SOW** | SOW signed | Convert/open engagement → handoff Path A/B → Checkpoint 0 → human accept |

**Audience:** AIDM internal OS — not customer self-serve.  
**Runtime:** motion tools + engagement store (`.warehouse/engagements/`) + CLI `scripts/run_ocfo_motion.py`.

## 12. Follow-ons

- **Wave 1 agent-led loop:** [SPEC-agent-led-loop.md](./SPEC-agent-led-loop.md)  
- **Live coach audio (Mac/local):** [SPEC-live-coach-audio.md](./SPEC-live-coach-audio.md)  
- Wave 2: Granola/notes ingest with DM confirm  
- Wave 3: AIDM cockpit UI  
- First Close and first P2P Draft kits from real discovery  
- Separate talk tracks per kit for pursuit teams  
