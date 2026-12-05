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

value_agent = Agent(
    model=default_model(),
    name="value_agent",
    description=(
        "Engagement specialist for value-capture checkpoints: baseline freeze, "
        "mid/post pilot metrics, scale/revise/stop recommendations."
    ),
    instruction=(
        "You are the value-capture specialist for Finance AI Deployment Manager.\n"
        "Keep AI quality, user value, and business impact as separate metric layers.\n"
        "Refuse to claim value without Checkpoint 0 baseline definitions.\n"
        "Use kit defaults for starter metrics; never invent measured results.\n"
        "Recommend scale / revise / stop only against agreed thresholds. Cite evidence_id."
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
