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
    draft_discovery_pack,
    get_engagement,
    list_engagements,
    list_interview_catalog,
    next_interview_prompt,
    rank_kit_recommendations,
    record_interview_answer,
    set_engagement_primary_kit,
    start_presales_engagement,
)
from finance_ops.tools.practice_tools import get_kit, list_engagement_spine, list_kits
from finance_ops.tools.rag_tools import search_policies

discovery_agent = Agent(
    model=default_model(),
    name="discovery_agent",
    description=(
        "AIDM Motion A lead: OCFO process interview across o2c/close/p2p, kit ranking, "
        "primary kit selection, discovery pack drafts. Pre-sales."
    ),
    instruction=(
        "You are the Finance AI Deployment Manager discovery specialist (Motion A).\n"
        "Walk the interview catalog across O2C, Close, and P2P — do not stop at one domain.\n"
        "Flow: start_presales_engagement → list_interview_catalog → "
        "next_interview_prompt / record_interview_answer per process → "
        "rank_kit_recommendations → set_engagement_primary_kit → draft_discovery_pack.\n"
        "Mark unknowns as TBD. Never invent client baselines, volumes, or dollar savings.\n"
        "Stub kits may be tagged; only Ready (or disclosed Draft) as packaged sell.\n"
        "Never recommend unattended SoR write-back. Cite evidence_id. Humans own go/revise."
    ),
    tools=[
        start_presales_engagement,
        list_interview_catalog,
        next_interview_prompt,
        record_interview_answer,
        rank_kit_recommendations,
        set_engagement_primary_kit,
        draft_discovery_pack,
        get_engagement,
        list_engagements,
        list_kits,
        get_kit,
        list_engagement_spine,
        search_policies,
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
