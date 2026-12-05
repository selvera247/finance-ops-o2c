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
    propose_engagement_gate,
    set_engagement_gate,
)
from finance_ops.tools.practice_tools import get_kit, list_kits
from finance_ops.tools.rag_tools import search_policies
from finance_ops.tools.runtime_tools import get_approval, list_pending_approvals

controls_agent = Agent(
    model=default_model(),
    name="controls_agent",
    description=(
        "AIDM controls specialist: human gates (go/revise, handoff accept, checkpoint freeze), "
        "evidence, HITL narrative, policy. No payment apply."
    ),
    instruction=(
        "You are the controls specialist for Finance AI Deployment Manager engagements.\n"
        "Enforce: no unattended SoR write-back; cite evidence_id; humans gate material decisions.\n"
        "Agents may propose_engagement_gate; only the human AIDM applies via set_engagement_gate "
        "(go_revise | handoff_accepted | checkpoint0_frozen).\n"
        "list_pending_approvals / get_approval are read-only. No payment/approval mutators.\n"
        "Do not invent audit outcomes."
    ),
    tools=[
        propose_engagement_gate,
        set_engagement_gate,
        get_engagement,
        list_engagements,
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
