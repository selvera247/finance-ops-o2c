"""Live coach — next-Q suggestions without engagement writes (SPEC pass bar)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from finance_ops.governance.rbac import is_tool_allowed
from finance_ops.practice import live_coach as lc
from finance_ops.practice import motions as mot
from finance_ops.practice.engagements import load_engagement
from finance_ops.tools import live_coach_tools


@pytest.fixture()
def warehouse(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    wh = tmp_path / "warehouse"
    wh.mkdir(parents=True, exist_ok=True)
    import data_plane.config as cfg
    import finance_ops.practice.engagements as eng_mod

    monkeypatch.setattr(cfg, "WAREHOUSE_DIR", wh)
    monkeypatch.setattr(eng_mod, "WAREHOUSE_DIR", wh)
    return wh


@pytest.fixture()
def coach_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / ".live_coach"
    root.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(lc, "live_coach_root", lambda: root)
    return root


def test_forbidden_mutators_include_record_and_gates() -> None:
    for name in (
        "record_interview_answer",
        "set_engagement_gate",
        "draft_discovery_pack",
        "note_domain_skip",
    ):
        assert lc.is_mutator_forbidden(name)
    assert not lc.is_mutator_forbidden("engagement_session_brief")
    assert not lc.is_mutator_forbidden("live_coach_suggest_next_question")


def test_session_window_roundtrip(coach_root: Path, warehouse: Path) -> None:
    eng = mot.start_presales(client="Acme", owner="CJ")
    init = lc.init_session("dryrun-001", engagement_id=eng["engagement_id"], client="Acme")
    assert init["writes_engagement"] is False
    lc.write_window("dryrun-001", "hello unmatched cash queue")
    got = lc.read_window("dryrun-001")
    assert "unmatched cash" in got["window_text"]
    assert got["writes_engagement"] is False


def test_suggest_does_not_mutate_engagement(coach_root: Path, warehouse: Path) -> None:
    eng = mot.start_presales(client="Acme", owner="CJ")
    eid = eng["engagement_id"]
    before = load_engagement(eid)
    assert before is not None
    snap = json.dumps(before, sort_keys=True, default=str)

    result = lc.suggest_for_engagement_id(
        eid,
        "We have a huge unmatched cash backlog in NetSuite every week for AR.",
    )
    assert result["writes_engagement"] is False
    assert result["engagement_unchanged"] is True
    assert result["catalog"]
    assert result["catalog"]["process_id"]
    assert result["spoken_question"]

    after = load_engagement(eid)
    assert json.dumps(after, sort_keys=True, default=str) == snap
    assert not (after or {}).get("interview")


def test_pass_bar_three_catalog_suggestions(coach_root: Path, warehouse: Path) -> None:
    eng = mot.start_presales(client="DryRunCo", owner="CJ")
    fixture_dir = Path(__file__).parent / "fixtures" / "live_coach"
    windows = [p.read_text(encoding="utf-8") for p in sorted(fixture_dir.glob("window_*.txt"))]
    assert len(windows) >= 3

    sim = lc.simulate_pass_bar(engagement=eng, windows=windows)
    assert sim["passed"] is True
    assert sim["cataloged_count"] >= 3
    assert sim["engagement_unchanged"] is True
    for s in sim["suggestions"]:
        assert s["writes_engagement"] is False
        assert s["catalog"]["process_id"]
        assert "Granola" in (s.get("caution") or "") or s.get("caution")


def test_domain_cue_biases_toward_close(coach_root: Path, warehouse: Path) -> None:
    eng = mot.start_presales(client="Acme", owner="CJ")
    result = lc.suggest_next_question(
        engagement=eng,
        window_text="Controller owns month-end close; BlackLine flux explain is the bottleneck.",
    )
    assert result["catalog"]["domain_id"] == "close"
    assert result["writes_engagement"] is False


def test_thin_window_follow_up(coach_root: Path, warehouse: Path) -> None:
    eng = mot.start_presales(client="Acme", owner="CJ")
    result = lc.suggest_next_question(engagement=eng, window_text="manual pain")
    assert result["catalog"]["kind"] == "follow_up"
    assert "owner" in result["spoken_question"].lower() or "system" in result["spoken_question"].lower()


def test_live_coach_tools_smoke(coach_root: Path, warehouse: Path) -> None:
    eng = mot.start_presales(client="Acme", owner="CJ")
    lc.init_session("t1", engagement_id=eng["engagement_id"])
    lc.write_window("t1", "AR unmatched remittance email exceptions weekly in NetSuite.")
    out = live_coach_tools.live_coach_suggest_next_question(
        eng["engagement_id"], session_id="t1"
    )
    assert out["status"] == "ok"
    assert out["writes_engagement"] is False
    forbidden = live_coach_tools.live_coach_forbidden_mutators()
    assert "record_interview_answer" in forbidden["forbidden_mutators"]


def test_live_coach_rbac_read_tools() -> None:
    for tool in (
        "live_coach_suggest_next_question",
        "live_coach_read_window",
        "live_coach_forbidden_mutators",
    ):
        ok, reason = is_tool_allowed("discovery_agent", tool)
        assert ok, f"{tool}: {reason}"
    denied, _ = is_tool_allowed("discovery_agent", "apply_payment_match")
    assert denied is False


def test_cli_simulate_pass_bar(coach_root: Path, warehouse: Path) -> None:
    import importlib.util

    path = Path(__file__).resolve().parents[1] / "scripts" / "live_coach" / "run_live_coach.py"
    spec = importlib.util.spec_from_file_location("run_live_coach", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    fixture = str(Path(__file__).parent / "fixtures" / "live_coach")
    assert mod.main(["simulate", "--session", "cli-sim", "--fixture-dir", fixture]) == 0
