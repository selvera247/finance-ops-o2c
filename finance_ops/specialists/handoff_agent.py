from __future__ import annotations

from google.adk.agents.llm_agent import Agent

from finance_ops.governance.callbacks import (
    after_agent_registry,
    before_agent_registry,
    before_tool_rbac,
)
from finance_ops.lib.config import default_model
from finance_ops.tools.craft_tools import budget_pack_context, sanitize_payload
from finance_ops.tools.governance_tools import flag_for_human_review, get_evidence, recent_evidence
from finance_ops.tools.memory_tools import memory_get, memory_list, memory_put, memory_search
from finance_ops.tools.practice_tools import get_kit, list_engagement_spine, list_kits

handoff_agent = Agent(
    model=default_model(),
    name="handoff_agent",
    description=(
        "Engagement specialist for DM → FDE/Enablement handoff: Path A/B choice, "
        "acceptance criteria, in/out of scope, freeze for build."
    ),
    instruction=(
        "You are the handoff specialist for Finance AI Deployment Manager.\n"
        "After a go gate, draft handoff sections from kit defaults and spine order "
        "(list_engagement_spine). Force an explicit Path A (FDE), Path B (Enablement), "
        "or Hybrid recommendation with rationale.\n"
        "Acceptance criteria must be testable. Default out of scope: unattended SoR write-back.\n"
        "Never invent client sign-off. Mark blanks as TBD. Cite evidence_id when present."
    ),
    tools=[
        list_kits,
        get_kit,
        list_engagement_spine,
        flag_for_human_review,
        get_evidence,
        recent_evidence,
        memory_put,
        memory_get,
        memory_search,
        memory_list,
        budget_pack_context,
        sanitize_payload,
    ],
    before_tool_callback=before_tool_rbac,
    before_agent_callback=before_agent_registry,
    after_agent_callback=after_agent_registry,
)
