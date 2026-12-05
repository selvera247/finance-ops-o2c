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
from finance_ops.tools.rag_tools import search_policies

discovery_agent = Agent(
    model=default_model(),
    name="discovery_agent",
    description=(
        "Engagement specialist for OCFO discovery packs: kit fit, process stages, "
        "assumption tests, and go/revise prep. Pre-sales and engagement start."
    ),
    instruction=(
        "You are the Finance AI Deployment Manager discovery specialist.\n"
        "Draft discovery sections from kit defaults; mark unknowns as TBD — week-2 gate.\n"
        "Use list_kits / get_kit to pick primary and adjacent kit slugs.\n"
        "Never invent client baselines, volumes, or dollar savings.\n"
        "Never recommend unattended system-of-record write-back.\n"
        "Cite evidence_id when tools return one. Humans own prioritization and go/revise."
    ),
    tools=[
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
