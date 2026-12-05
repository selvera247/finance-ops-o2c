"""Read-only live coach tools — never mutate engagements."""

from __future__ import annotations

from typing import Any

from finance_ops.lib.evidence import record_evidence
from finance_ops.practice import live_coach as lc


def live_coach_suggest_next_question(
    engagement_id: str,
    window_text: str = "",
    session_id: str = "",
) -> dict[str, Any]:
    """Suggest next catalog question from brief + live ASR window. Does not write ENG-*.

    Prefer session_id to load `.live_coach/<session>/window.txt` when window_text is empty.
    """
    try:
        if session_id.strip() and not window_text.strip():
            result = lc.suggest_for_session(session_id.strip())
        else:
            result = lc.suggest_for_engagement_id(engagement_id.strip(), window_text)
        evidence = record_evidence(
            agent="discovery_agent",
            action="live_coach_suggest_next_question",
            inputs={
                "engagement_id": engagement_id,
                "session_id": session_id or None,
                "window_chars": len(window_text or ""),
            },
            outputs={
                "writes_engagement": False,
                "catalog": (result.get("catalog") or {}).get("process_id"),
            },
            sources=["practice:live_coach", "practice:kit_registry"],
        )
        return {
            "status": "ok",
            "evidence_id": evidence["evidence_id"],
            "writes_engagement": False,
            **result,
        }
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "error": str(exc), "writes_engagement": False}


def live_coach_read_window(session_id: str, max_chars: int = 4000) -> dict[str, Any]:
    """Read live coach window.txt scratch (not engagement store)."""
    try:
        result = lc.read_window(session_id, max_chars=max_chars)
        evidence = record_evidence(
            agent="discovery_agent",
            action="live_coach_read_window",
            inputs={"session_id": session_id, "max_chars": max_chars},
            outputs={"chars": len(result.get("window_text") or "")},
            sources=["practice:live_coach"],
        )
        return {"status": "ok", "evidence_id": evidence["evidence_id"], **result}
    except Exception as exc:  # noqa: BLE001
        return {"status": "error", "error": str(exc), "writes_engagement": False}


def live_coach_forbidden_mutators() -> dict[str, Any]:
    """List engagement mutators forbidden during live-coach sessions."""
    return {
        "status": "ok",
        "forbidden_mutators": sorted(lc.FORBIDDEN_ENGAGEMENT_MUTATORS),
        "writes_engagement": False,
    }
