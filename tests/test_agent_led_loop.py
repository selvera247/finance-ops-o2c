"""Wave 1 agent-led loop — brief, advance, thin follow-ups, domain policy."""

from __future__ import annotations

from pathlib import Path

import pytest

from finance_ops.governance.rbac import is_tool_allowed
from finance_ops.practice import motions as mot
from finance_ops.practice.agent_loop import is_thin_answer, suggest_follow_up
from finance_ops.tools import motion_tools


@pytest.fixture()
def warehouse(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    wh = tmp_path / "warehouse"
    wh.mkdir(parents=True, exist_ok=True)
    import data_plane.config as cfg
    import finance_ops.practice.engagements as eng_mod

    monkeypatch.setattr(cfg, "WAREHOUSE_DIR", wh)
    monkeypatch.setattr(eng_mod, "WAREHOUSE_DIR", wh)
    return wh


def test_thin_answer_heuristic() -> None:
    assert is_thin_answer("pain")
    assert is_thin_answer("manual backlog hours stuck")
    assert not is_thin_answer(
        "AR team owns unmatched cash in NetSuite queue; about 40 exceptions per week via email remittance."
    )
    follow = suggest_follow_up(process_id="cash-app", question_id="q1", answer="manual pain")
    assert follow and follow["needed"]


def test_domain_policy_blocks_rank_until_satisfied(warehouse: Path) -> None:
    eng = mot.start_presales(client="Acme", owner="CJ")
    eid = eng["engagement_id"]
    mot.record_answer(eid, process_id="cash-app", question_id="q1", answer="Manual NetSuite queue owned by AR, ~30/week")
    with pytest.raises(ValueError, match="domain coverage"):
        mot.refresh_rankings(eid)

    mot.note_domain_skip(eid, "close", "Sponsor deferred close until phase 2")
    mot.note_domain_skip(eid, "p2p", "Out of pursuit scope this quarter")
    ranked = mot.refresh_rankings(eid)
    assert ranked["recommendations"]


def test_session_brief_and_advance(warehouse: Path) -> None:
    eng = mot.start_presales(client="Acme", owner="CJ")
    eid = eng["engagement_id"]
    brief = mot.engagement_session_brief(eid)
    assert brief["next_action"]["status"] == "ask"
    assert brief["domain_policy"]["may_rank"] is False

    action = mot.advance_interview(eid)
    assert action["status"] == "ask"
    prompt = action["prompt"]
    result = mot.record_answer_with_loop(
        eid,
        process_id=prompt["process_id"],
        question_id=prompt["question_id"],
        answer="ok",  # thin → follow-up
    )
    assert result["follow_up"] and result["next_action"]["status"] == "follow_up"

    result = mot.record_answer_with_loop(
        eid,
        process_id=prompt["process_id"],
        question_id=prompt["question_id"],
        answer="Controller team owns close checklist in BlackLine; slips on IC most weeks.",
    )
    # same question already recorded — still returns structure
    assert "next_action" in result


def test_agent_led_simulation_multi_domain(warehouse: Path) -> None:
    """Deterministic loop: advance without naming processes; satisfy all domains."""
    eng = mot.start_presales(client="SimCo", owner="CJ")
    eid = eng["engagement_id"]
    rich = (
        "Process owner is the AR lead using SAP with email evidence; "
        "roughly twenty exceptions each week in the shared queue."
    )
    # Answer one process fully via auto-advance (enough to start o2c)
    for _ in range(8):
        action = mot.advance_interview(eid)
        if action.get("status") != "ask":
            break
        p = action["prompt"]
        if p["domain_id"] != "o2c":
            break
        mot.record_answer_with_loop(
            eid,
            process_id=p["process_id"],
            question_id=p["question_id"],
            answer=rich,
        )

    # Force remaining domains via skip (simulates agent asking AIDM to skip)
    brief = mot.engagement_session_brief(eid)
    for domain in brief["domain_policy"]["unsatisfied_domains"]:
        if domain == "o2c":
            continue
        mot.note_domain_skip(eid, domain, f"Simulated skip for {domain} after triage")

    brief = mot.engagement_session_brief(eid)
    assert brief["domain_policy"]["may_rank"] is True
    ranked = mot.refresh_rankings(eid)
    assert ranked["recommendations"]
    mot.set_primary_kit(eid, ranked["recommendations"][0]["kit_slug"])
    drafted = mot.draft_discovery_pack(eid)
    assert drafted["discovery_draft"]
    proposal = mot.propose_engagement_gate(eid, "go_revise", "go", note="ready for sponsor")
    assert proposal["applied"] is False
    from finance_ops.practice.engagements import load_engagement

    loaded = load_engagement(eid)
    assert loaded and loaded.get("gates", {}).get("go_revise") is None


def test_motion_tools_wave1(warehouse: Path) -> None:
    started = motion_tools.start_presales_engagement("Beta", "CJ")
    eid = started["engagement_id"]
    brief = motion_tools.engagement_session_brief(eid)
    assert brief["status"] == "ok"
    adv = motion_tools.advance_interview(eid)
    assert adv["status"] == "ok"
    thin = motion_tools.suggest_follow_up("cash-app", "q1", "pain")
    assert thin["needed"] is True
    prop = motion_tools.propose_engagement_gate(eid, "go_revise", "revise", "need close coverage")
    assert prop["status"] == "ok"
    assert prop["proposal"]["applied"] is False


def test_wave1_rbac() -> None:
    for tool in (
        "engagement_session_brief",
        "advance_interview",
        "suggest_follow_up",
        "note_domain_skip",
        "propose_engagement_gate",
    ):
        ok, reason = is_tool_allowed("discovery_agent", tool)
        assert ok, f"{tool}: {reason}"
    ok, _ = is_tool_allowed("controls_agent", "propose_engagement_gate")
    assert ok
