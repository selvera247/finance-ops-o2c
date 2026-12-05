# OCFO — Finance AI Deployment Manager practice

**Product framing:** AI Deployment Manager OS for Finance — run pre-sales discovery and post-win build/enable across OCFO (O2C, close, P2P).  
**O2C cash-app** is the flagship **kit** and reference build, not the product ceiling.

**Practice:** Eliza — OpenAI Advanced Partner; AI-native consulting; growing OCFO practice.  
**Role:** Senior AI Deployment Manager, Finance — discovery, structured requirements, FDE/Enablement partnership, testing, measured value, pattern extraction.  
**Thesis:** AI inside delivery; discovery → reusable structured output; measurement contract per engagement; standardized handoffs; human judgment on prioritization, controls, context.

## Spec & registry

| Doc | Purpose |
| --- | --- |
| [SPEC.md](./SPEC.md) | Executable product spec + MVP acceptance |
| [MOTIONS.md](./MOTIONS.md) | Agentic Motion A (pre-sales) + Motion B (post-SOW) — AIDM-only |
| [SPEC-agent-led-loop.md](./SPEC-agent-led-loop.md) | Wave 1: agent-led interview loop + next steps (Wave 2/3) |
| [SPEC-live-coach-audio.md](./SPEC-live-coach-audio.md) | Half-day experiment: Mac + local Whisper live coach (Granola = SoR) |
| [live-coach/COACH_PROMPT.md](./live-coach/COACH_PROMPT.md) | Prompt template for live coach dry-run |
| [`evals/live_coach/`](../../evals/live_coach/) | L1 transcript-segment gold scoreboard (primary coach quality measure) |
| `scripts/live_coach/run_live_coach.py` | init / window / suggest / simulate (no ENG writes) |
| [kit-registry.md](./kit-registry.md) | Full kit library (Ready / Draft / Stub) |
| `finance_ops/practice/kit_registry.yaml` | Machine-readable registry for agents/tools |
| `finance_ops/practice/interview_catalog.yaml` | OCFO processes to interview (o2c/close/p2p) |

**Audience:** Internal for the AI Deployment Manager (and FDE/Enablement). Not customer self-serve.

### Agentic motions (quick start)

```bash
# Motion A — pre-sales interview across OCFO
PYTHONPATH=. python scripts/run_ocfo_motion.py presales --client "Acme" --owner "CJ"
PYTHONPATH=. python scripts/run_ocfo_motion.py catalog
PYTHONPATH=. python scripts/run_ocfo_motion.py interview --engagement ENG-... --process cash-app
PYTHONPATH=. python scripts/run_ocfo_motion.py rank --engagement ENG-...
PYTHONPATH=. python scripts/run_ocfo_motion.py set-kit --engagement ENG-... --kit cash-app-exceptions
PYTHONPATH=. python scripts/run_ocfo_motion.py draft-discovery --engagement ENG-... --export

# Motion B — post-SOW kickoff
PYTHONPATH=. python scripts/run_ocfo_motion.py postsow --client "Acme" --sow SOW-1 --kit cash-app-exceptions --from-engagement ENG-...
PYTHONPATH=. python scripts/run_ocfo_motion.py handoff --engagement ENG-... --path A --export
PYTHONPATH=. python scripts/run_ocfo_motion.py checkpoint0 --engagement ENG-... --export
```

## Spine templates

1. [Discovery output format](./ocfo-discovery-output-format.md)
2. [DM → FDE/Enablement handoff](./ocfo-handoff-package-template.md)
3. [Value-capture checkpoint](./ocfo-value-capture-checkpoint.md)
4. [Internal ops mirror](./ocfo-internal-ops-mirror.md)

**Spine:** Discover → Gate → Handoff → Build/Enable → Pilot → Value checkpoint → Pattern extract → Kit update

## Flagship kit

- [Cash-app exceptions](./ocfo-kit-cash-app-exceptions.md) — Ready · pre-sales demo + post-win kickoff packaged

All other process/platform kits: see [kit-registry.md](./kit-registry.md).

## Engagement agents (runtime)

ADK specialists (draft assistants; humans gate material decisions):

- `discovery_agent` · `controls_agent` · `handoff_agent` · `value_agent`

Practice tools: `list_kits`, `get_kit`, `list_engagement_spine` (read-only).

O2C reference specialists (`invoice_agent`, `payments_agent`, `contracts_agent`, `reconciliation_agent`) remain for the cash-app build.

## Reference build

AR cash-app Copilot and portfolio runtime live under [`docs/`](../) (architecture, Copilot MVP, eval, Cloud Run).
