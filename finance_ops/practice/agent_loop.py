"""Wave 1 agent-led loop helpers — session brief, advance, thin follow-ups, domain policy."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any

from finance_ops.practice.interview import (
    InterviewCatalogError,
    get_process,
    interview_coverage,
    list_catalog,
    next_prompt,
    rank_recommendations,
)

_PAIN_ONLY = (
    "manual",
    "hours",
    "backlog",
    "exception",
    "pain",
    "stuck",
    "rework",
    "delay",
    "spreadsheet",
)
_SPECIFICITY_CUES = (
    "owner",
    "erp",
    "sap",
    "netsuite",
    "oracle",
    "workday",
    "email",
    "slack",
    "portal",
    "bank",
    "queue",
    "percent",
    "%",
    "volume",
    "count",
    "hour",
    "day",
    "week",
    "team",
    "ar ",
    "ap ",
    "controller",
    "analyst",
)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def answer_text(raw: Any) -> str:
    if isinstance(raw, dict):
        return str(raw.get("text") or "")
    return str(raw or "")


def is_thin_answer(text: str) -> bool:
    t = (text or "").strip()
    if len(t) < 40:
        return True
    words = re.findall(r"[a-z0-9%]+", t.lower())
    if len(words) < 8:
        return True
    joined = " ".join(words)
    has_pain = any(p in joined for p in _PAIN_ONLY)
    has_cue = any(c in joined for c in _SPECIFICITY_CUES)
    if has_pain and not has_cue:
        return True
    return False


def suggest_follow_up(
    *,
    process_id: str,
    question_id: str,
    answer: str,
) -> dict[str, Any] | None:
    if not is_thin_answer(answer):
        return None
    try:
        proc = get_process(process_id)
    except InterviewCatalogError:
        proc = {"process_name": process_id, "domain_id": "unknown"}
    return {
        "needed": True,
        "process_id": process_id,
        "process_name": proc.get("process_name"),
        "domain_id": proc.get("domain_id"),
        "question_id": question_id,
        "reason": "thin_answer",
        "prompt": (
            f"Follow-up on {proc.get('process_name')} ({question_id}): "
            "who owns this, which system holds the work, and roughly what volume "
            "(per week / month)? Do not invent numbers — say unknown if needed."
        ),
    }


def domain_satisfaction(engagement: dict[str, Any]) -> dict[str, Any]:
    coverage = interview_coverage(engagement)
    skips = dict(engagement.get("domain_skips") or {})
    domains: list[dict[str, Any]] = []
    for bucket in coverage["domains"]:
        did = bucket["domain_id"]
        skip = skips.get(did)
        satisfied = bool(bucket.get("started")) or bool(skip and str(skip.get("reason") or "").strip())
        domains.append(
            {
                **bucket,
                "skipped": bool(skip),
                "skip_reason": (skip or {}).get("reason"),
                "satisfied": satisfied,
            }
        )
    unsatisfied = [d["domain_id"] for d in domains if not d["satisfied"]]
    return {
        "domains": domains,
        "unsatisfied_domains": unsatisfied,
        "all_domains_satisfied": len(unsatisfied) == 0,
        "may_rank": len(unsatisfied) == 0,
        "may_draft_discovery": len(unsatisfied) == 0,
    }


def note_domain_skip(engagement: dict[str, Any], domain_id: str, reason: str) -> dict[str, Any]:
    domain = domain_id.strip().lower()
    known = {d["domain_id"] for d in interview_coverage(engagement)["domains"]}
    if domain not in known:
        raise ValueError(f"unknown domain: {domain_id}")
    reason_s = (reason or "").strip()
    if len(reason_s) < 8:
        raise ValueError("skip reason required (min 8 chars)")
    skips = dict(engagement.get("domain_skips") or {})
    skips[domain] = {"reason": reason_s, "at": _now_iso(), "by": engagement.get("owner")}
    engagement["domain_skips"] = skips
    return engagement


def _process_progress(engagement: dict[str, Any], process_id: str) -> dict[str, Any]:
    proc = get_process(process_id)
    answers = ((engagement.get("interview") or {}).get(process_id) or {}).get("answers") or {}
    total = len(proc["prompts"])
    done = sum(1 for i in range(total) if f"q{i + 1}" in answers)
    return {
        "process_id": process_id,
        "domain_id": proc["domain_id"],
        "answered": done,
        "total": total,
        "complete": done >= total,
        "started": done > 0,
    }


def choose_next_process(engagement: dict[str, Any]) -> dict[str, Any] | None:
    """Pick next process: incomplete started → unstarted in unsatisfied domain → any unstarted."""
    catalog = list_catalog()
    sat = domain_satisfaction(engagement)
    unsatisfied = set(sat["unsatisfied_domains"])

    incomplete: list[str] = []
    unstarted_priority: list[str] = []
    unstarted_other: list[str] = []

    for item in catalog:
        pid = item["process_id"]
        progress = _process_progress(engagement, pid)
        if progress["complete"]:
            continue
        if progress["started"]:
            incomplete.append(pid)
        elif item["domain_id"] in unsatisfied:
            unstarted_priority.append(pid)
        else:
            unstarted_other.append(pid)

    for pid in incomplete + unstarted_priority + unstarted_other:
        return {
            "process_id": pid,
            "process_name": get_process(pid)["process_name"],
            "domain_id": get_process(pid)["domain_id"],
        }
    return None


def advance_interview(engagement: dict[str, Any], *, process_id: str | None = None) -> dict[str, Any]:
    """Return the next concrete question; optionally bound to a process."""
    if process_id:
        prompt = next_prompt(engagement, process_id)
        if prompt.get("question_id"):
            return {"status": "ask", "prompt": prompt, "selection": "explicit_process"}
        # process complete — fall through to next process
    nxt_proc = choose_next_process(engagement)
    if not nxt_proc:
        sat = domain_satisfaction(engagement)
        return {
            "status": "catalog_complete",
            "prompt": None,
            "domain_policy": sat,
            "message": "All catalog prompts answered or no remaining processes.",
        }
    prompt = next_prompt(engagement, nxt_proc["process_id"])
    return {"status": "ask", "prompt": prompt, "selection": "auto", "next_process": nxt_proc}


def session_brief(engagement: dict[str, Any]) -> dict[str, Any]:
    coverage = interview_coverage(engagement)
    policy = domain_satisfaction(engagement)
    ranked = rank_recommendations(engagement)
    advance = advance_interview(engagement)
    started = coverage["processes_started"]
    total = coverage["processes_total"] or 1
    return {
        "engagement_id": engagement.get("engagement_id"),
        "motion": engagement.get("motion"),
        "client": engagement.get("client"),
        "status": engagement.get("status"),
        "primary_kit": engagement.get("primary_kit"),
        "coverage_pct": round(100.0 * started / total, 1),
        "coverage": coverage,
        "domain_policy": policy,
        "top_kits": ranked[:5],
        "next_action": advance,
        "soft_autonomy": {
            "may_chain_draft_tools": True,
            "may_set_gates": False,
            "use_propose_engagement_gate": True,
        },
        "guidance": _guidance(policy, advance, ranked),
    }


def _guidance(policy: dict[str, Any], advance: dict[str, Any], ranked: list[dict[str, Any]]) -> str:
    if advance.get("status") == "ask":
        p = advance.get("prompt") or {}
        return (
            f"Ask next: [{p.get('domain_id')}/{p.get('process_id')} {p.get('question_id')}] "
            f"{p.get('prompt')}"
        )
    if not policy.get("all_domains_satisfied"):
        missing = ", ".join(policy.get("unsatisfied_domains") or [])
        return f"Domains not satisfied ({missing}): interview or note_domain_skip before rank/draft."
    if ranked:
        return (
            f"Coverage OK. Top kit `{ranked[0].get('kit_slug')}` — "
            "set_engagement_primary_kit then draft_discovery_pack; propose_engagement_gate for go/revise."
        )
    return "Coverage OK but no rankings yet — record more answers or rank_kit_recommendations."


def propose_gate(
    engagement: dict[str, Any],
    gate: str,
    decision: str,
    *,
    note: str = "",
) -> dict[str, Any]:
    key = gate.strip().lower()
    if key not in {"go_revise", "handoff_accepted", "checkpoint0_frozen"}:
        raise ValueError("unknown gate")
    return {
        "proposed": True,
        "applied": False,
        "gate": key,
        "decision": decision.strip(),
        "note": note.strip(),
        "engagement_id": engagement.get("engagement_id"),
        "instruction": (
            "Human must call set_engagement_gate with the same gate/decision to apply. "
            "Agents must not self-apply gates."
        ),
        "at": _now_iso(),
    }
