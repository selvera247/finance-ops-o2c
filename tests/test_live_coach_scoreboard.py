"""Live-coach L1 segment scoreboard (transcript gold)."""

from __future__ import annotations

from pathlib import Path

import pytest

from evals.live_coach.checkers import check_segment, summarize_scoreboard
from evals.live_coach.gold import Segment, SegmentExpect, load_gold
from evals.live_coach.run_scoreboard import main, run_scenario
from finance_ops.practice import live_coach as lc
from finance_ops.practice import motions as mot


@pytest.fixture()
def warehouse(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    wh = tmp_path / "warehouse"
    wh.mkdir(parents=True, exist_ok=True)
    import data_plane.config as cfg
    import finance_ops.practice.engagements as eng_mod

    monkeypatch.setattr(cfg, "WAREHOUSE_DIR", wh)
    monkeypatch.setattr(eng_mod, "WAREHOUSE_DIR", wh)
    return wh


def test_load_gold_has_discovery_scenario() -> None:
    gold = load_gold()
    assert gold.version.startswith("live-coach-gold")
    assert gold.scenarios
    sc = gold.scenarios[0]
    assert sc.id == "discovery-call-synthetic-v1"
    assert len(sc.segments) >= 6


def test_check_segment_catalog_and_no_write() -> None:
    seg = Segment(
        id="t1",
        window="unmatched cash",
        expect=SegmentExpect(
            domain_id="o2c",
            process_id="cash-app",
            question_id="q1",
            kind="catalog",
            writes_engagement=False,
        ),
    )
    ok = check_segment(
        scenario_id="x",
        segment=seg,
        suggestion={
            "spoken_question": "Who owns unmatched cash?",
            "catalog": {
                "domain_id": "o2c",
                "process_id": "cash-app",
                "question_id": "q1",
                "kind": "catalog",
            },
            "writes_engagement": False,
            "caution": "Live ASR is not authoritative — confirm from Granola after the call.",
        },
    )
    assert ok.passed and ok.catalog_hit and ok.no_write

    bad = check_segment(
        scenario_id="x",
        segment=seg,
        suggestion={
            "spoken_question": "x",
            "catalog": {
                "domain_id": "p2p",
                "process_id": "ap-invoice",
                "question_id": "q1",
                "kind": "catalog",
            },
            "writes_engagement": False,
        },
    )
    assert not bad.passed
    assert not bad.domain_hit


def test_p2p_domain_cue_beats_ambiguous_invoice_word(warehouse: Path) -> None:
    """Regression: AP invoice / three-way must not stick on o2c via bare 'invoice'."""
    eng = mot.start_presales(client="EvalCo", owner="eval")
    result = lc.suggest_next_question(
        engagement=eng,
        window_text=(
            "On procure-to-pay, AP invoice exceptions and three-way match breaks "
            "are the weekly grind for the vendor team when receipts lag."
        ),
    )
    assert result["catalog"]["domain_id"] == "p2p"
    assert result["writes_engagement"] is False


def test_scoreboard_meets_gold_targets() -> None:
    gold = load_gold()
    results = run_scenario(gold)
    board = summarize_scoreboard(gold, results)
    assert board.segment_count >= 6
    assert board.no_write_rate == 1.0
    assert all(board.targets_met.values()), board.targets_met
    assert board.pass_rate >= float(gold.targets.get("pass_rate_min", 0.75))


def test_cli_scoreboard_exit_zero() -> None:
    assert main([]) == 0
    assert main(["--json"]) == 0


def test_cli_write_results(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    # Copy is unnecessary — runner writes relative evals/results under cwd
    (tmp_path / "evals").mkdir()
    # gold path absolute so chdir does not break loader
    gold = Path(__file__).resolve().parents[1] / "evals" / "live_coach" / "gold.yaml"
    assert main(["--gold", str(gold), "--write-results"]) == 0
    assert (tmp_path / "evals" / "results" / "live_coach_latest.md").is_file()
    assert (tmp_path / "evals" / "results" / "live_coach_latest.json").is_file()
