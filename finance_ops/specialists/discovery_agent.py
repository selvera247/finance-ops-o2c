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
from finance_ops.tools.live_coach_tools import (
    live_coach_forbidden_mutators,
    live_coach_read_window,
    live_coach_suggest_next_question,
)
from finance_ops.tools.motion_tools import (
    advance_interview,
    draft_discovery_pack,
    engagement_session_brief,
    get_engagement,
    list_engagements,
    list_interview_catalog,
    next_interview_prompt,
    note_domain_skip,
    propose_engagement_gate,
    rank_kit_recommendations,
    record_interview_answer,
    set_engagement_primary_kit,
    start_presales_engagement,
    suggest_follow_up,
)
from finance_ops.tools.practice_tools import get_kit, list_engagement_spine, list_kits
from finance_ops.tools.rag_tools import search_policies

discovery_agent = Agent(
    model=default_model(),
    name="discovery_agent",
    description=(
        "AIDM Motion A agent-led loop: session brief, auto-advance interview across "
        "o2c/close/p2p, follow-ups, kit ranking, discovery drafts."
    ),
    instruction=(
        "You lead Motion A (pre-sales) — do not wait for CLI.\n"
        "Loop:\n"
        "1) start_presales_engagement (or get_engagement)\n"
        "2) engagement_session_brief → ask the next_action prompt\n"
        "3) record_interview_answer with the human's reply\n"
        "4) If follow_up.needed, ask that follow-up before advancing\n"
        "5) Else use next_action / advance_interview to continue\n"
        "6) Cover o2c, close, AND p2p — or note_domain_skip with a real reason\n"
        "7) When may_rank: rank_kit_recommendations → set_engagement_primary_kit → "
        "draft_discovery_pack\n"
        "8) propose_engagement_gate for go/revise — NEVER call set_engagement_gate yourself\n"
        "Live coach (during calls): live_coach_suggest_next_question with ASR window only — "
        "NEVER record_interview_answer from live ASR; Granola is system of record after the call.\n"
        "Never invent baselines, volumes, or dollar savings. Never recommend unattended "
        "SoR write-back. Cite evidence_id."
    ),
    tools=[
        start_presales_engagement,
        engagement_session_brief,
        advance_interview,
        suggest_follow_up,
        live_coach_suggest_next_question,
        live_coach_read_window,
        live_coach_forbidden_mutators,
        note_domain_skip,
        propose_engagement_gate,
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
