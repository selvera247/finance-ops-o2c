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
from finance_ops.tools.motion_tools import (
    draft_handoff_package,
    get_engagement,
    list_engagements,
    set_engagement_primary_kit,
    start_postsow_engagement,
)
from finance_ops.tools.practice_tools import get_kit, list_engagement_spine, list_kits

handoff_agent = Agent(
    model=default_model(),
    name="handoff_agent",
    description=(
        "AIDM Motion B lead: post-SOW kickoff, Path A/B/Hybrid handoff drafts, "
        "freeze scope for FDE or Enablement."
    ),
    instruction=(
        "You are the handoff specialist for Finance AI Deployment Manager (Motion B).\n"
        "Flow: start_postsow_engagement (optionally from_engagement) → ensure primary kit → "
        "draft_handoff_package with Path A (FDE), B (Enablement), or Hybrid → "
        "human accepts via set_engagement_gate (handoff_accepted) on controls_agent / coordinator.\n"
        "Default out of scope: unattended SoR write-back. Never invent client sign-off.\n"
        "Cite evidence_id. One primary workflow per package."
    ),
    tools=[
        start_postsow_engagement,
        draft_handoff_package,
        set_engagement_primary_kit,
        get_engagement,
        list_engagements,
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
