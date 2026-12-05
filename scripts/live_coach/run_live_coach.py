#!/usr/bin/env python3
"""CLI for live coach scratch + next-Q suggestions (no engagement writes)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from finance_ops.practice import live_coach as lc
from finance_ops.practice import motions as mot


def _print(data: Any) -> None:
    print(json.dumps(data, indent=2, default=str))


def cmd_init(args: argparse.Namespace) -> int:
    _print(lc.init_session(args.session, engagement_id=args.engagement, client=args.client or ""))
    return 0


def cmd_window(args: argparse.Namespace) -> int:
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    else:
        text = args.text or ""
    _print(lc.write_window(args.session, text, append=bool(args.append)))
    return 0


def cmd_suggest(args: argparse.Namespace) -> int:
    if args.session:
        _print(lc.suggest_for_session(args.session, window_text=args.window or None))
    else:
        window = args.window or ""
        if args.file:
            window = Path(args.file).read_text(encoding="utf-8")
        _print(lc.suggest_for_engagement_id(args.engagement, window))
    return 0


def cmd_simulate(args: argparse.Namespace) -> int:
    """CI / dry-run: prove pass bar with fixture windows (no audio hardware)."""
    eng = mot.start_presales(client=args.client or "DryRunCo", owner=args.owner or "CJ")
    eid = eng["engagement_id"]
    session = args.session or "simulate-001"
    lc.init_session(session, engagement_id=eid, client=eng["client"])

    windows = [
        "We spend hours every day on unmatched cash in the AR queue.",
        "Close is mostly fine but flux narratives take forever in BlackLine.",
        "AP three-way match breaks are painful for the vendor team each week.",
    ]
    # Optional fixture file overrides
    if args.fixture_dir:
        paths = sorted(Path(args.fixture_dir).glob("window_*.txt"))
        if paths:
            windows = [p.read_text(encoding="utf-8") for p in paths]

    result = lc.simulate_pass_bar(engagement=eng, windows=windows)
    for i, w in enumerate(windows):
        lc.write_window(session, w)
        suggestion = lc.suggest_for_session(session)
        result.setdefault("session_suggestions", []).append(
            {"window_preview": w[:80], "suggestion": suggestion}
        )

    # Re-load engagement — interview must still be empty
    from finance_ops.practice.engagements import load_engagement

    loaded = load_engagement(eid)
    result["engagement_id"] = eid
    result["session_id"] = session
    result["interview_empty"] = not bool((loaded or {}).get("interview"))
    result["passed"] = bool(result["passed"] and result["interview_empty"])
    _print(result)
    return 0 if result["passed"] else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Live coach CLI (scratch + suggest only)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init", help="Create .live_coach/<session>")
    p.add_argument("--session", required=True)
    p.add_argument("--engagement", required=True)
    p.add_argument("--client", default="")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("window", help="Write window.txt from --text or --file")
    p.add_argument("--session", required=True)
    p.add_argument("--text", default="")
    p.add_argument("--file", default="")
    p.add_argument("--append", action="store_true")
    p.set_defaults(func=cmd_window)

    p = sub.add_parser("suggest", help="Suggest next catalog question (no ENG write)")
    p.add_argument("--session", default="")
    p.add_argument("--engagement", default="")
    p.add_argument("--window", default="")
    p.add_argument("--file", default="")
    p.set_defaults(func=cmd_suggest)

    p = sub.add_parser("simulate", help="Pass-bar simulation with fixture windows")
    p.add_argument("--session", default="simulate-001")
    p.add_argument("--client", default="DryRunCo")
    p.add_argument("--owner", default="CJ")
    p.add_argument("--fixture-dir", default="")
    p.set_defaults(func=cmd_simulate)

    args = parser.parse_args(argv)
    if args.cmd == "suggest" and not args.session and not args.engagement:
        print("error: --session or --engagement required", file=sys.stderr)
        return 2
    try:
        return int(args.func(args))
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
