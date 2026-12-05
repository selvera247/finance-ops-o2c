"""AIDM Motion A/B — interview catalog, engagements, ranking, drafts."""

from __future__ import annotations

from pathlib import Path

import pytest

from finance_ops.governance.rbac import is_tool_allowed
from finance_ops.practice import motions as mot
from finance_ops.practice.interview import list_catalog, load_interview_catalog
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


def test_interview_catalog_covers_three_domains() -> None:
    cat = load_interview_catalog()
    domains = {d["id"] for d in cat["domains"]}
    assert domains == {"o2c", "close", "p2p"}
    procs = list_catalog()
    assert len(procs) >= 12
    assert any(p["process_id"] == "cash-app" for p in procs)


def test_presales_interview_rank_and_discovery(warehouse: Path) -> None:
    eng = mot.start_presales(client="Acme", owner="CJ")
    eid = eng["engagement_id"]
    assert eid.startswith("ENG-")

    prompt = mot.get_next_interview_prompt(eid, "cash-app")
    assert prompt["question_id"] == "q1"
    mot.record_answer(eid, process_id="cash-app", question_id="q1", answer="Manual backlog every day, hours of exceptions")
    mot.record_answer(eid, process_id="cash-app", question_id="q2", answer="Mostly cash-app exceptions in spreadsheet")
    mot.record_answer(
        eid,
        process_id="close-checklist",
        question_id="q1",
        answer="Close is fine, low pain",
    )
    mot.note_domain_skip(eid, "p2p", "Out of scope for this pursuit")

    ranked = mot.refresh_rankings(eid)
    assert ranked["recommendations"]
    top = ranked["recommendations"][0]
    assert "cash-app" in top["kit_slug"] or top["kit_slug"] == "cash-app-exceptions"

    eng = mot.set_primary_kit(eid, "cash-app-exceptions")
    assert eng["primary_kit"] == "cash-app-exceptions"
    eng = mot.draft_discovery_pack(eid)
    assert eng["discovery_draft"]["header"]["primary_kit"] == "cash-app-exceptions"
    assert eng["discovery_draft"]["controls_default"].startswith("No unattended")


def test_postsow_handoff_and_checkpoint(warehouse: Path) -> None:
    src = mot.start_presales(client="Acme", owner="CJ")
    eid = src["engagement_id"]
    mot.record_answer(
        eid,
        process_id="cash-app",
        question_id="q1",
        answer="AR owns unmatched cash in NetSuite; about 25 exceptions weekly.",
    )
    mot.note_domain_skip(eid, "close", "Deferred close until phase 2")
    mot.note_domain_skip(eid, "p2p", "Out of scope for this pursuit")
    mot.set_primary_kit(eid, "cash-app-exceptions")
    mot.draft_discovery_pack(eid)

    post = mot.start_postsow(
        client="Acme",
        owner="CJ",
        sow_id="SOW-9",
        from_engagement=src["engagement_id"],
    )
    assert post["motion"] == "postsow"
    assert post["primary_kit"] == "cash-app-exceptions"
    assert post["sow"]["id"] == "SOW-9"

    post = mot.draft_handoff_package(post["engagement_id"], build_path="A")
    assert post["handoff_draft"]["cover"]["build_path"] == "FDE"
    post = mot.open_checkpoint_0(post["engagement_id"])
    assert "baseline" in post["checkpoint0_draft"]["status"].lower() or "Checkpoint 0" in post["checkpoint0_draft"]["status"]

    post = mot.set_gate(post["engagement_id"], "handoff_accepted", "accepted", note="ready")
    assert post["gates"]["handoff_accepted"]["decision"] == "accepted"


def test_motion_tools_smoke(warehouse: Path) -> None:
    started = motion_tools.start_presales_engagement("Beta", "CJ")
    assert started["status"] == "ok"
    eid = started["engagement_id"]
    catalog = motion_tools.list_interview_catalog(domain="o2c")
    assert catalog["status"] == "ok"
    assert catalog["count"] >= 1
    nxt = motion_tools.next_interview_prompt(eid, "cash-app")
    assert nxt["status"] == "ok"
    qid = nxt["prompt"]["question_id"]
    recorded = motion_tools.record_interview_answer(eid, "cash-app", qid, "painful manual queue")
    assert recorded["status"] == "ok"


def test_motion_rbac_allowlists() -> None:
    ok, _ = is_tool_allowed("discovery_agent", "start_presales_engagement")
    assert ok
    ok, _ = is_tool_allowed("handoff_agent", "draft_handoff_package")
    assert ok
    ok, _ = is_tool_allowed("value_agent", "open_checkpoint_0")
    assert ok
    ok, _ = is_tool_allowed("controls_agent", "set_engagement_gate")
    assert ok
    denied, _ = is_tool_allowed("discovery_agent", "apply_payment_match")
    assert denied is False


def test_cli_help() -> None:
    from scripts import run_ocfo_motion

    # scripts may not be a package — import by path
    import importlib.util

    path = Path(__file__).resolve().parents[1] / "scripts" / "run_ocfo_motion.py"
    spec = importlib.util.spec_from_file_location("run_ocfo_motion", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.main(["catalog"]) == 0
