#!/usr/bin/env python3
"""CLI for AIDM OCFO motions (pre-sales interview + post-SOW kickoff)."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from finance_ops.practice import motions as mot
from finance_ops.practice.engagements import load_engagement
from finance_ops.practice.interview import list_catalog


def _print(data: Any) -> None:
    print(json.dumps(data, indent=2, default=str))


def cmd_presales(args: argparse.Namespace) -> int:
    record = mot.start_presales(client=args.client, owner=args.owner, notes=args.notes or "")
    _print({"engagement_id": record["engagement_id"], "motion": "presales", "client": record["client"]})
    print("\nNext: list processes, then interview each domain.", file=sys.stderr)
    print("  PYTHONPATH=. python scripts/run_ocfo_motion.py catalog", file=sys.stderr)
    print(
        f"  PYTHONPATH=. python scripts/run_ocfo_motion.py interview --engagement {record['engagement_id']} --process cash-app",
        file=sys.stderr,
    )
    return 0


def cmd_postsow(args: argparse.Namespace) -> int:
    record = mot.start_postsow(
        client=args.client,
        owner=args.owner,
        sow_id=args.sow,
        primary_kit=args.kit or None,
        from_engagement=args.from_engagement or None,
        notes=args.notes or "",
    )
    _print({"engagement_id": record["engagement_id"], "motion": "postsow", "sow": record.get("sow")})
    return 0


def cmd_catalog(args: argparse.Namespace) -> int:
    items = list_catalog(domain=args.domain or None)
    _print({"count": len(items), "processes": items})
    return 0


def cmd_interview(args: argparse.Namespace) -> int:
    process = args.process
    if not process:
        action = mot.advance_interview(args.engagement)
        if action.get("status") != "ask":
            _print(action)
            return 0
        prompt = action["prompt"]
        process = prompt["process_id"]
    else:
        prompt = mot.get_next_interview_prompt(args.engagement, process)
    if prompt.get("question_id") is None:
        _print({"status": "complete", "process_id": process, "prompt": prompt})
        return 0
    if args.answer is None and not args.skip:
        _print({"status": "awaiting_answer", "prompt": prompt})
        print(
            "\nProvide --answer '...' or --skip, then re-run to advance.",
            file=sys.stderr,
        )
        return 0
    result = mot.record_answer_with_loop(
        args.engagement,
        process_id=process,
        question_id=str(prompt["question_id"]),
        answer=args.answer or "",
        mark_skipped=bool(args.skip),
    )
    _print(
        {
            "recorded": prompt["question_id"],
            "engagement_id": args.engagement,
            "follow_up": result["follow_up"],
            "next_action": result["next_action"],
            "session_brief": result["session_brief"],
        }
    )
    return 0


def cmd_brief(args: argparse.Namespace) -> int:
    _print(mot.engagement_session_brief(args.engagement))
    return 0


def cmd_advance(args: argparse.Namespace) -> int:
    _print(mot.advance_interview(args.engagement, process_id=args.process or None))
    return 0


def cmd_skip_domain(args: argparse.Namespace) -> int:
    record = mot.note_domain_skip(args.engagement, args.domain, args.reason)
    _print({"engagement_id": record["engagement_id"], "domain_skips": record.get("domain_skips")})
    return 0


def cmd_propose_gate(args: argparse.Namespace) -> int:
    _print(mot.propose_engagement_gate(args.engagement, args.gate, args.decision, note=args.note or ""))
    return 0


def cmd_rank(args: argparse.Namespace) -> int:
    _print(mot.refresh_rankings(args.engagement))
    return 0


def cmd_set_kit(args: argparse.Namespace) -> int:
    adjacent = [x.strip() for x in (args.adjacent or "").split(",") if x.strip()] or None
    record = mot.set_primary_kit(args.engagement, args.kit, adjacent=adjacent)
    _print(
        {
            "engagement_id": record["engagement_id"],
            "primary_kit": record.get("primary_kit"),
            "adjacent_kits": record.get("adjacent_kits"),
            "packaged_sell_ok": record.get("packaged_sell_ok"),
        }
    )
    return 0


def cmd_draft_discovery(args: argparse.Namespace) -> int:
    record = mot.draft_discovery_pack(args.engagement)
    _print(record.get("discovery_draft"))
    if args.export:
        path = mot.export_engagement_markdown(args.engagement)
        print(f"exported {path}", file=sys.stderr)
    return 0


def cmd_handoff(args: argparse.Namespace) -> int:
    record = mot.draft_handoff_package(args.engagement, build_path=args.path)
    _print(record.get("handoff_draft"))
    if args.export:
        path = mot.export_engagement_markdown(args.engagement)
        print(f"exported {path}", file=sys.stderr)
    return 0


def cmd_checkpoint0(args: argparse.Namespace) -> int:
    record = mot.open_checkpoint_0(args.engagement)
    _print(record.get("checkpoint0_draft"))
    if args.export:
        path = mot.export_engagement_markdown(args.engagement)
        print(f"exported {path}", file=sys.stderr)
    return 0


def cmd_gate(args: argparse.Namespace) -> int:
    record = mot.set_gate(args.engagement, args.gate, args.decision, note=args.note or "")
    _print({"engagement_id": record["engagement_id"], "gates": record.get("gates"), "status": record.get("status")})
    return 0


def cmd_show(args: argparse.Namespace) -> int:
    record = load_engagement(args.engagement)
    if not record:
        print(f"unknown engagement: {args.engagement}", file=sys.stderr)
        return 1
    _print(record)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="AIDM OCFO motions CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("presales", help="Start Motion A engagement")
    p.add_argument("--client", required=True)
    p.add_argument("--owner", default="AIDM")
    p.add_argument("--notes", default="")
    p.set_defaults(func=cmd_presales)

    p = sub.add_parser("postsow", help="Start Motion B engagement")
    p.add_argument("--client", required=True)
    p.add_argument("--owner", default="AIDM")
    p.add_argument("--sow", required=True)
    p.add_argument("--kit", default="")
    p.add_argument("--from-engagement", default="")
    p.add_argument("--notes", default="")
    p.set_defaults(func=cmd_postsow)

    p = sub.add_parser("catalog", help="List interview processes")
    p.add_argument("--domain", default="")
    p.set_defaults(func=cmd_catalog)

    p = sub.add_parser("interview", help="Show/record next interview prompt (omit --process to auto-advance)")
    p.add_argument("--engagement", required=True)
    p.add_argument("--process", default="")
    p.add_argument("--answer", default=None)
    p.add_argument("--skip", action="store_true")
    p.set_defaults(func=cmd_interview)

    p = sub.add_parser("brief", help="Agent-led session brief")
    p.add_argument("--engagement", required=True)
    p.set_defaults(func=cmd_brief)

    p = sub.add_parser("advance", help="Auto-select next interview question")
    p.add_argument("--engagement", required=True)
    p.add_argument("--process", default="")
    p.set_defaults(func=cmd_advance)

    p = sub.add_parser("skip-domain", help="Skip o2c|close|p2p with reason")
    p.add_argument("--engagement", required=True)
    p.add_argument("--domain", required=True)
    p.add_argument("--reason", required=True)
    p.set_defaults(func=cmd_skip_domain)

    p = sub.add_parser("propose-gate", help="Propose gate without applying")
    p.add_argument("--engagement", required=True)
    p.add_argument("--gate", required=True, choices=["go_revise", "handoff_accepted", "checkpoint0_frozen"])
    p.add_argument("--decision", required=True)
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_propose_gate)

    p = sub.add_parser("rank", help="Rank kit recommendations")
    p.add_argument("--engagement", required=True)
    p.set_defaults(func=cmd_rank)

    p = sub.add_parser("set-kit", help="Set primary kit")
    p.add_argument("--engagement", required=True)
    p.add_argument("--kit", required=True)
    p.add_argument("--adjacent", default="")
    p.set_defaults(func=cmd_set_kit)

    p = sub.add_parser("draft-discovery", help="Draft discovery pack")
    p.add_argument("--engagement", required=True)
    p.add_argument("--export", action="store_true")
    p.set_defaults(func=cmd_draft_discovery)

    p = sub.add_parser("handoff", help="Draft handoff package")
    p.add_argument("--engagement", required=True)
    p.add_argument("--path", default="A", help="A | B | Hybrid")
    p.add_argument("--export", action="store_true")
    p.set_defaults(func=cmd_handoff)

    p = sub.add_parser("checkpoint0", help="Open Checkpoint 0 scaffold")
    p.add_argument("--engagement", required=True)
    p.add_argument("--export", action="store_true")
    p.set_defaults(func=cmd_checkpoint0)

    p = sub.add_parser("gate", help="Record human gate decision")
    p.add_argument("--engagement", required=True)
    p.add_argument("--gate", required=True, choices=["go_revise", "handoff_accepted", "checkpoint0_frozen"])
    p.add_argument("--decision", required=True)
    p.add_argument("--note", default="")
    p.set_defaults(func=cmd_gate)

    p = sub.add_parser("show", help="Show engagement JSON")
    p.add_argument("--engagement", required=True)
    p.set_defaults(func=cmd_show)

    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except Exception as exc:  # noqa: BLE001
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
