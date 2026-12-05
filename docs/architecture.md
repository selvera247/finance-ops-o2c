# Finance Ops Multi-Agent — Architecture

## Goal

**Product framing:** Finance AI Deployment Manager OS (OCFO practice) with an
O2C cash-app **flagship kit** as the reference Data→AI build.

Demo-ready portfolio system: engagement-lifecycle agents for discovery /
controls / handoff / value, plus O2C specialists for AR collections, cash
application, contracts, and knowledge-graph reconciliation — with
evidence/governance hooks suitable for client architecture conversations.

Practice spec: [ocfo-practice/SPEC.md](ocfo-practice/SPEC.md) · kit registry:
[ocfo-practice/kit-registry.md](ocfo-practice/kit-registry.md).

## Agent topology

```
finance_ops_coordinator
├── discovery_agent        # engagement: discovery packs, kit fit
├── controls_agent         # engagement: gates, evidence, HITL narrative
├── handoff_agent          # engagement: Path A/B, ACs, freeze handoff
├── value_agent            # engagement: checkpoints, scale/revise/stop
├── invoice_agent          # O2C reference: invoices, aging
├── payments_agent         # O2C reference: cash app / unmatched
├── contracts_agent        # O2C reference: terms, credit, SLA
└── reconciliation_agent   # O2C reference: GraphRAG walks + policy RAG
```

Delegation uses ADK `sub_agents` (LLM-driven routing by specialist
`description` + coordinator `instruction`). Engagement agents use practice tools (`list_kits`, `get_kit`,
`list_engagement_spine`) plus **AIDM motion tools** (pre-sales interview /
post-SOW handoff) and must not call payment/approval mutators.

Motions (AIDM-only): [ocfo-practice/MOTIONS.md](ocfo-practice/MOTIONS.md) —
Motion A interviews o2c/close/p2p; Motion B kicks off after SOW.

## Data plane (current → target)

See also [data-to-ai-architecture.md](data-to-ai-architecture.md) for the full E2E stack.

| Layer | Local E2E (now) | Production target |
| --- | --- | --- |
| Operational data | DuckDB warehouse (from `data/*.json`) | BigQuery `finance_ops` |
| Pipelines | `pipelines/batch` + stream simulator | Pub/Sub → Dataflow → BigQuery |
| Features / ML | `customer_features` table | Vertex Feature Store / scheduled SQL |
| Semantic graph | `kg_nodes` / `kg_edges` in warehouse | Neo4j / Spanner Graph + sync jobs |
| Vectors / RAG | local hash embeddings + cosine | Vertex AI Vector Search + embeddings |
| Runtime | `adk run` / `adk web` | Cloud Run or Vertex Agent Runtime |
| IaC / runtime | `infra/terraform` + **Cloud Run live** | https://finance-ops-301858971164.us-central1.run.app |

## Governance / AgentOps

Every tool call can emit an evidence record under `.evidence/EVD-*.json`:

- `evidence_id`, timestamp, agent, action
- inputs / outputs summary
- source citations (`fixture:…`, `policy:…`)
- `needs_review` flag for human escalation

Coordinator tools: `search_policies`, `flag_for_human_review`,
`get_evidence`, `recent_evidence`, `bigquery_status`.

## Client narrative (interview / workshop)

1. **Discovery:** which AR exceptions burn the most analyst time?
2. **Architecture:** agents on a governed data plane, not a chatbot on PDFs.
3. **Trade-offs:** fixture/local latency vs BigQuery freshness; keyword RAG vs
   Vector Search recall; auto-match thresholds vs human review cost.
4. **Safety:** no silent write-offs; evidence required for recommended actions.
5. **Roadmap:** fixtures → BigQuery → Vector Search → GraphRAG → AgentOps evals.

## Test ladder

| Rung | What | Command |
| --- | --- | --- |
| L0 | Fixture/unit smoke | `pytest`, `evals/run_eval.py` |
| L1 | Live chat (AI Studio) | `adk run finance_ops` / `adk web` |
| L1 | Live-coach segment gold | `python evals/live_coach/run_scoreboard.py` |
| L1 | Copilot scoreboard | `python evals/copilot/run_scoreboard.py` |
| L2 | Trajectory scoring | `python evals/run_trajectory_eval.py` (`--dry-run` without key) |
| L3+ | BigQuery / Vector / deploy | See roadmap below |

L2 scores each `evals/cases.yaml` case on mentions, `evidence_id`,
`needs_review`, and preferred specialist author. Reports land in
`evals/results/latest.md`.

## Runtime primitives (closed gaps)

See [runtime-gaps.md](runtime-gaps.md):

- Fallback router (warehouse/API → Playwright)
- Circuit breaker (max tool calls / depth)
- HITL approval store + local HTTP stub
- Durable file-checkpoint DAG
- Typed A2A Pydantic handoffs
- GitHub Actions CI (pytest + L2 dry-run)

## Shipped increments (master layer complete)

See [master-layer-complete.md](master-layer-complete.md).

- **L7** CFO/CTO one-pager — [cfo-cto-one-pager.md](cfo-cto-one-pager.md)
- **L3** BigQuery mode in repository + adapter fallback — [bigquery-l3.md](bigquery-l3.md)
- **#8 Slack HITL** notify + link-button resume — [hitl-slack.md](hitl-slack.md)
- Durable DAG **signal()** for Temporal-shaped HITL resume hooks
- Smoke: `scripts/smoke_master_layer.py`

## Cloud ladder L4–L6 (shipped + live)

See [l4-l5-l6-complete.md](l4-l5-l6-complete.md) · [master-plan-status.md](master-plan-status.md).

1. **L4** Vertex embeddings + Vector Search / ME simulator (live search after bootstrap).
2. **L5** GraphStore: duckdb · sqlite · neo4j (bootstrap syncs KG on Cloud Run).
3. **L6** Cloud Run live via GitHub continuous deploy + FastAPI serving.

## Parking lot (optional)

Scripts: [parking-lot-go-live.md](parking-lot-go-live.md) · `scripts/go_live_parking_lot.sh`.

1. Live Matching Engine index + `FINANCE_OPS_VECTOR_INDEX_ENDPOINT`.
2. Managed Neo4j / Spanner Graph in GCP (compose path exists locally).
3. Enable BigQuery API + load demo tables in the live project.
4. ADK Agent Engine on the same Cloud Run image (`FINANCE_OPS_SERVE_MODE=adk` or `adk deploy agent_engine`).
5. Slack interactive payloads with signing secret (link buttons work now).
