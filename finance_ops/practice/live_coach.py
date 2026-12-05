"""Live coach (Mac + local Whisper experiment) — coaching only, no engagement writes.

See docs/ocfo-practice/SPEC-live-coach-audio.md.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from finance_ops.lib.paths import REPO_ROOT
from finance_ops.practice.agent_loop import (
    is_thin_answer,
    session_brief,
    suggest_follow_up,
)
from finance_ops.practice.engagements import load_engagement
from finance_ops.practice.interview import get_process, list_catalog

LIVE_COACH_DIRNAME = ".live_coach"

# Motion / practice tools that must never be invoked by the live-coach path.
FORBIDDEN_ENGAGEMENT_MUTATORS: frozenset[str] = frozenset(
    {
        "record_interview_answer",
        "note_domain_skip",
        "set_engagement_gate",
        "set_engagement_primary_kit",
        "rank_kit_recommendations",
        "draft_discovery_pack",
        "draft_handoff_package",
        "open_checkpoint_0",
        "start_presales_engagement",
        "start_postsow_engagement",
    }
)

# Longer / more specific cues score higher so "ap invoice" / "three-way" beat
# ambiguous words that also appear in AR copy (e.g. bare "invoice").
_DOMAIN_CUES: dict[str, tuple[str, ...]] = {
    "o2c": (
        "cash app",
        "cash-app",
        "unmatched",
        "remittance",
        "ar exception",
        "accounts receivable",
        "collections",
        "ar ",
    ),
    "close": (
        "month-end close",
        "month end close",
        "close calendar",
        "flux",
        "journal",
        "reconcile",
        "accrual",
        "intercompany",
        "blackline",
        "controller",
    ),
    "p2p": (
        "procure-to-pay",
        "accounts payable",
        "ap invoice",
        "ap ",
        "purchase order",
        "three-way",
        "3-way",
        "vendor",
        "payment run",
        "p2p",
    ),
}


class LiveCoachError(RuntimeError):
    pass


def live_coach_root() -> Path:
    return REPO_ROOT / LIVE_COACH_DIRNAME


def session_dir(session_id: str) -> Path:
    safe = re.sub(r"[^a-zA-Z0-9._-]+", "-", (session_id or "").strip()) or "session"
    return live_coach_root() / safe


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def init_session(
    session_id: str,
    *,
    engagement_id: str,
    client: str = "",
) -> dict[str, Any]:
    """Create `.live_coach/<session>/` scratch layout (no engagement mutation)."""
    path = session_dir(session_id)
    path.mkdir(parents=True, exist_ok=True)
    (path / "engagement_id.txt").write_text(engagement_id.strip() + "\n", encoding="utf-8")
    meta = {
        "session_id": path.name,
        "engagement_id": engagement_id.strip(),
        "client": client,
        "created_at": _now_iso(),
        "writes_engagement": False,
    }
    (path / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    (path / "window.txt").write_text("", encoding="utf-8")
    (path / "coach_notes.md").write_text(
        f"# Live coach notes — {path.name}\n\n"
        f"engagement: `{engagement_id}`\n\n"
        "Live ASR is coaching only. Granola is system of record.\n",
        encoding="utf-8",
    )
    return {"status": "ok", **meta, "path": str(path)}


def write_window(session_id: str, text: str, *, append: bool = False) -> dict[str, Any]:
    path = session_dir(session_id)
    if not path.is_dir():
        raise LiveCoachError(f"unknown session: {session_id}")
    window = path / "window.txt"
    body = text if text.endswith("\n") or text == "" else text + "\n"
    if append and window.is_file():
        prev = window.read_text(encoding="utf-8")
        window.write_text(prev + body, encoding="utf-8")
    else:
        window.write_text(body, encoding="utf-8")
    return {
        "status": "ok",
        "session_id": path.name,
        "window_path": str(window),
        "chars": len(window.read_text(encoding="utf-8")),
        "writes_engagement": False,
    }


def read_window(session_id: str, *, max_chars: int = 4000) -> dict[str, Any]:
    path = session_dir(session_id) / "window.txt"
    if not path.is_file():
        raise LiveCoachError(f"missing window.txt for session: {session_id}")
    text = path.read_text(encoding="utf-8")
    if max_chars > 0 and len(text) > max_chars:
        text = text[-max_chars:]
    return {
        "status": "ok",
        "session_id": session_id,
        "window_text": text,
        "writes_engagement": False,
    }


def read_engagement_id(session_id: str) -> str:
    path = session_dir(session_id) / "engagement_id.txt"
    if not path.is_file():
        raise LiveCoachError(f"missing engagement_id.txt for session: {session_id}")
    eid = path.read_text(encoding="utf-8").strip()
    if not eid:
        raise LiveCoachError("engagement_id empty")
    return eid


def _cue_domains(window_text: str) -> list[str]:
    """Return domains ordered by cue strength (strongest first)."""
    low = (window_text or "").lower()
    scored: list[tuple[int, str]] = []
    for domain, cues in _DOMAIN_CUES.items():
        matched = [c for c in cues if c in low]
        if not matched:
            continue
        # Prefer more hits and longer phrases (specificity).
        score = sum(len(c) for c in matched) + 10 * len(matched)
        scored.append((score, domain))
    scored.sort(key=lambda row: (-row[0], row[1]))
    return [domain for _, domain in scored]


def _prompt_from_brief(brief: dict[str, Any]) -> dict[str, Any] | None:
    nxt = brief.get("next_action") or {}
    if nxt.get("status") == "ask" and isinstance(nxt.get("prompt"), dict):
        return dict(nxt["prompt"])
    return None


def _first_unanswered_in_domain(engagement: dict[str, Any], domain_id: str) -> dict[str, Any] | None:
    for item in list_catalog(domain=domain_id):
        proc = get_process(item["process_id"])
        answers = ((engagement.get("interview") or {}).get(item["process_id"]) or {}).get("answers") or {}
        for idx, prompt in enumerate(proc["prompts"]):
            qid = f"q{idx + 1}"
            if qid not in answers:
                return {
                    "domain_id": domain_id,
                    "process_id": item["process_id"],
                    "process_name": item["process_name"],
                    "question_id": qid,
                    "prompt": prompt,
                    "kit_slugs": item["kit_slugs"],
                }
    return None


def suggest_next_question(
    *,
    engagement: dict[str, Any],
    window_text: str,
) -> dict[str, Any]:
    """Deterministic next-Q coach from brief + live window. Never mutates engagement."""
    brief = session_brief(engagement)
    window = (window_text or "").strip()
    base = _prompt_from_brief(brief)

    # Prefer domain cued by live window when that domain still has unanswered prompts.
    for domain in _cue_domains(window):
        cued = _first_unanswered_in_domain(engagement, domain)
        if cued:
            base = cued
            break

    if base is None:
        return {
            "status": "ok",
            "spoken_question": (
                "We have catalog coverage for now — after the call, structure answers from Granola only."
            ),
            "catalog": None,
            "why": "No remaining catalog prompts in brief next_action.",
            "caution": "Do not write live ASR into the engagement store.",
            "writes_engagement": False,
            "forbidden_mutators": sorted(FORBIDDEN_ENGAGEMENT_MUTATORS),
            "brief_guidance": brief.get("guidance"),
        }

    follow = None
    if window and is_thin_answer(window):
        follow = suggest_follow_up(
            process_id=str(base.get("process_id")),
            question_id=str(base.get("question_id") or "q1"),
            answer=window,
        )

    if follow and follow.get("needed"):
        spoken = follow["prompt"]
        why = "Live window looks thin — ask owner/system/volume before advancing."
        catalog = {
            "domain_id": follow.get("domain_id") or base.get("domain_id"),
            "process_id": follow.get("process_id") or base.get("process_id"),
            "process_name": follow.get("process_name") or base.get("process_name"),
            "question_id": follow.get("question_id") or base.get("question_id"),
            "kind": "follow_up",
        }
    else:
        spoken = str(base.get("prompt") or "")
        why = "From engagement_session_brief next_action (adjusted by live domain cues if any)."
        catalog = {
            "domain_id": base.get("domain_id"),
            "process_id": base.get("process_id"),
            "process_name": base.get("process_name"),
            "question_id": base.get("question_id"),
            "kind": "catalog",
        }

    return {
        "status": "ok",
        "spoken_question": spoken,
        "catalog": catalog,
        "why": why,
        "caution": "Live ASR is not authoritative — confirm from Granola after the call.",
        "writes_engagement": False,
        "forbidden_mutators": sorted(FORBIDDEN_ENGAGEMENT_MUTATORS),
        "brief_guidance": brief.get("guidance"),
        "coverage_pct": brief.get("coverage_pct"),
        "domain_policy": brief.get("domain_policy"),
    }


def suggest_for_engagement_id(engagement_id: str, window_text: str) -> dict[str, Any]:
    record = load_engagement(engagement_id)
    if not record:
        raise LiveCoachError(f"unknown engagement: {engagement_id}")
    before = json.dumps(record.get("interview") or {}, sort_keys=True)
    suggestion = suggest_next_question(engagement=record, window_text=window_text)
    after_record = load_engagement(engagement_id)
    after = json.dumps((after_record or {}).get("interview") or {}, sort_keys=True)
    if before != after:
        raise LiveCoachError("live coach mutated engagement interview — abort")
    suggestion["engagement_id"] = engagement_id
    suggestion["engagement_unchanged"] = True
    return suggestion


def suggest_for_session(session_id: str, *, window_text: str | None = None) -> dict[str, Any]:
    eid = read_engagement_id(session_id)
    if window_text is None:
        window_text = read_window(session_id)["window_text"]
    result = suggest_for_engagement_id(eid, window_text)
    # Append coach note locally only
    notes = session_dir(session_id) / "coach_notes.md"
    if notes.is_file():
        with notes.open("a", encoding="utf-8") as fh:
            fh.write(f"\n## {_now_iso()}\n")
            fh.write(f"- spoken: {result.get('spoken_question')}\n")
            fh.write(f"- catalog: {result.get('catalog')}\n")
            fh.write(f"- why: {result.get('why')}\n")
    result["session_id"] = session_id
    return result


def is_mutator_forbidden(tool_name: str) -> bool:
    return (tool_name or "").strip() in FORBIDDEN_ENGAGEMENT_MUTATORS


def simulate_pass_bar(
    *,
    engagement: dict[str, Any],
    windows: list[str],
) -> dict[str, Any]:
    """Run ≥3 coach suggestions; assert catalog pointers and no writes flag."""
    suggestions: list[dict[str, Any]] = []
    interview_before = json.dumps(engagement.get("interview") or {}, sort_keys=True)
    for window in windows:
        suggestions.append(suggest_next_question(engagement=engagement, window_text=window))
    interview_after = json.dumps(engagement.get("interview") or {}, sort_keys=True)
    cataloged = [
        s
        for s in suggestions
        if s.get("catalog")
        and s["catalog"].get("process_id")
        and s.get("writes_engagement") is False
    ]
    return {
        "status": "ok",
        "suggestion_count": len(suggestions),
        "cataloged_count": len(cataloged),
        "passed": len(cataloged) >= 3 and interview_before == interview_after,
        "engagement_unchanged": interview_before == interview_after,
        "suggestions": suggestions,
        "writes_engagement": False,
    }
