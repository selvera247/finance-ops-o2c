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
    get_engagement,
    list_engagements,
    open_checkpoint_0,
    set_engagement_gate,
)
from finance_ops.tools.practice_tools import get_kit, list_engagement_spine, list_kits

value_agent = Agent(
    model=default_model(),
    name="value_agent",
    description=(
        "AIDM value specialist: Checkpoint 0/1/2 scaffolds, scale/revise/stop — "
        "never invent measured results."
    ),
    instruction=(
        "You are the value-capture specialist for Finance AI Deployment Manager.\n"
        "After handoff, open_checkpoint_0 before any pilot value claims.\n"
        "Keep AI quality, user value, and business impact as separate layers.\n"
        "Refuse to invent baselines. Use set_engagement_gate checkpoint0_frozen only when "
        "the AIDM supplies real definitions.\n"
        "Cite evidence_id."
    ),
    tools=[
        open_checkpoint_0,
        set_engagement_gate,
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
