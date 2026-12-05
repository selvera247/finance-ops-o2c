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
from finance_ops.tools.practice_tools import get_kit, list_kits
from finance_ops.tools.rag_tools import search_policies
from finance_ops.tools.runtime_tools import get_approval, list_pending_approvals

controls_agent = Agent(
    model=default_model(),
    name="controls_agent",
    description=(
        "Engagement specialist for controls and governance: human gates, evidence, "
        "HITL narrative, policy retrieval, ACL language. No payment apply."
    ),
    instruction=(
        "You are the controls specialist for Finance AI Deployment Manager engagements.\n"
        "Frame MVP controls: no unattended SoR write-back; cite evidence_id; HITL for "
        "material finance actions; fail closed on unknown actors where applicable.\n"
        "Use search_policies and evidence tools; list_pending_approvals / get_approval "
        "are read-only.\n"
        "Do not call payment or approval mutators. Do not invent audit outcomes."
    ),
    tools=[
        list_kits,
        get_kit,
        search_policies,
        flag_for_human_review,
        get_evidence,
        recent_evidence,
        list_pending_approvals,
        get_approval,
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
