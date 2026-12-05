#!/usr/bin/env python3
"""Live-coach segment scoreboard (transcript-first eval).

Measures: after each conversation window, did the coach suggest an acceptable
next catalog question — without writing the engagement store.

  PYTHONPATH=. python evals/live_coach/run_scoreboard.py
  PYTHONPATH=. python evals/live_coach/run_scoreboard.py --json
  PYTHONPATH=. python evals/live_coach/run_scoreboard.py --min-pass-rate 0.75

Audio later: same gold expects; supply per-segment ASR text via --windows-dir.
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evals.live_coach.checkers import SegmentCheckResult, check_segment, summarize_scoreboard  # noqa: E402
from evals.live_coach.gold import CommitAfter, GoldSet, load_gold  # noqa: E402
from finance_ops.practice import live_coach as lc  # noqa: E402
from finance_ops.practice import motions as mot  # noqa: E402
from finance_ops.practice.engagements import load_engagement  # noqa: E402


@contextmanager
def _isolated_warehouse() -> Iterator[Path]:
    """Keep scoreboard engagements out of the real warehouse."""
    import data_plane.config as cfg
    import finance_ops.practice.engagements as eng_mod

    with tempfile.TemporaryDirectory(prefix="live-coach-eval-") as tmp:
        wh = Path(tmp) / "warehouse"
        wh.mkdir(parents=True, exist_ok=True)
        prev_cfg = cfg.WAREHOUSE_DIR
        prev_eng = eng_mod.WAREHOUSE_DIR
        cfg.WAREHOUSE_DIR = wh
        eng_mod.WAREHOUSE_DIR = wh
        try:
            yield wh
        finally:
            cfg.WAREHOUSE_DIR = prev_cfg
            eng_mod.WAREHOUSE_DIR = prev_eng


def _apply_commits(engagement_id: str, commits: list[CommitAfter]) -> None:
    for row in commits:
        mot.record_answer(
            engagement_id,
            process_id=row.process_id,
            question_id=row.question_id,
            answer=row.answer,
        )


def _window_text(seg: Any, windows_dir: Path | None) -> str:
    if windows_dir is not None:
        path = windows_dir / f"{seg.id}.txt"
        if path.is_file():
            return path.read_text(encoding="utf-8").strip()
    return seg.window


def run_scenario(
    gold: GoldSet,
    scenario_id: str | None = None,
    *,
    windows_dir: Path | None = None,
) -> list[SegmentCheckResult]:
    results: list[SegmentCheckResult] = []
    with _isolated_warehouse():
        for scenario in gold.scenarios:
            if scenario_id and scenario.id != scenario_id:
                continue
            eng = mot.start_presales(client=scenario.client, owner="eval-live-coach")
            eid = eng["engagement_id"]
            for seg in scenario.segments:
                if seg.seed_answers:
                    _apply_commits(eid, seg.seed_answers)
                record = load_engagement(eid)
                assert record is not None
                interview_before = json.dumps(record.get("interview") or {}, sort_keys=True)

                window = _window_text(seg, windows_dir)
                suggestion = lc.suggest_next_question(engagement=record, window_text=window)
                # Coach must not mutate — re-load and compare
                after = load_engagement(eid)
                interview_after = json.dumps((after or {}).get("interview") or {}, sort_keys=True)
                if interview_before != interview_after:
                    suggestion = dict(suggestion)
                    suggestion["writes_engagement"] = True
                    suggestion["spoken_question"] = suggestion.get("spoken_question") or ""
                    suggestion["catalog"] = suggestion.get("catalog")

                check = check_segment(scenario_id=scenario.id, segment=seg, suggestion=suggestion)
                if interview_before != interview_after:
                    check.notes.append("engagement interview mutated during suggest")
                    check.no_write = False
                    check.passed = False
                results.append(check)

                # Simulate post-call Granola confirm for sequential state
                if seg.commit_after:
                    _apply_commits(eid, seg.commit_after)
    return results


def render_markdown(board: Any) -> str:
    lines = [
        f"# Live-coach scoreboard ({board.version})",
        "",
        f"- segments: {board.segment_count}",
        f"- pass_rate: {board.pass_rate:.3f} (passed {board.passed} / failed {board.failed})",
        f"- catalog_hit_rate: {board.catalog_hit_rate:.3f}",
        f"- domain_hit_rate: {board.domain_hit_rate:.3f}",
        f"- kind_hit_rate: {board.kind_hit_rate:.3f}",
        f"- no_write_rate: {board.no_write_rate:.3f}",
        "",
        "## Targets",
        "",
    ]
    for k, ok in board.targets_met.items():
        lines.append(f"- `{k}`: {'PASS' if ok else 'FAIL'} (target {board.targets.get(k)})")
    lines += ["", "## Segments", ""]
    for s in board.segments:
        mark = "PASS" if s.passed else "FAIL"
        lines.append(
            f"- **{s.scenario_id}/{s.segment_id}** {mark} — "
            f"pred `{s.predicted_domain_id}/{s.predicted_process_id}/{s.predicted_question_id}` "
            f"kind={s.predicted_kind}"
        )
        for note in s.notes:
            lines.append(f"  - {note}")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Live-coach segment scoreboard")
    parser.add_argument("--gold", default="", help="Path to gold.yaml")
    parser.add_argument("--scenario", default="", help="Run one scenario id")
    parser.add_argument(
        "--windows-dir",
        default="",
        help="Optional dir of <segment_id>.txt ASR windows (L2); falls back to gold text",
    )
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--min-pass-rate", type=float, default=None)
    parser.add_argument(
        "--write-results",
        action="store_true",
        help="Write evals/results/live_coach_latest.{json,md}",
    )
    args = parser.parse_args(argv)

    gold_path = Path(args.gold) if args.gold else None
    gold = load_gold(gold_path)
    windows_dir = Path(args.windows_dir) if args.windows_dir else None
    results = run_scenario(gold, scenario_id=args.scenario or None, windows_dir=windows_dir)
    if not results:
        print("error: no segments scored", file=sys.stderr)
        return 2
    board = summarize_scoreboard(gold, results)

    if args.write_results:
        out_dir = Path("evals/results")
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "live_coach_latest.json").write_text(
            json.dumps(board.to_dict(), indent=2), encoding="utf-8"
        )
        (out_dir / "live_coach_latest.md").write_text(render_markdown(board), encoding="utf-8")

    if args.json:
        print(json.dumps(board.to_dict(), indent=2))
    else:
        print(render_markdown(board))

    min_pass = args.min_pass_rate
    if min_pass is None:
        min_pass = float(gold.targets.get("pass_rate_min", 0.75))
    targets_ok = all(board.targets_met.values())
    return 0 if board.pass_rate >= min_pass and targets_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
