"""Orchestration for AIDM Motion A (pre-sales) and Motion B (post-SOW)."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from finance_ops.lib.paths import REPO_ROOT
from finance_ops.practice.engagements import (
    create_engagement,
    load_engagement,
    save_engagement,
)
from finance_ops.practice.agent_loop import (
    advance_interview as _advance_interview,
    domain_satisfaction,
    note_domain_skip as _note_domain_skip,
    propose_gate as _propose_gate,
    session_brief as _session_brief,
    suggest_follow_up,
)
from finance_ops.practice.interview import (
    InterviewCatalogError,
    get_process,
    interview_coverage,
    list_catalog,
    next_prompt,
    rank_recommendations,
)
from finance_ops.practice.kits import get_kit


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _require(engagement_id: str) -> dict[str, Any]:
    record = load_engagement(engagement_id)
    if not record:
        raise ValueError(f"unknown engagement: {engagement_id}")
    return record


def start_presales(*, client: str, owner: str, notes: str = "") -> dict[str, Any]:
    return create_engagement(motion="presales", client=client, owner=owner, notes=notes)


def start_postsow(
    *,
    client: str,
    owner: str,
    sow_id: str,
    primary_kit: str | None = None,
    from_engagement: str | None = None,
    notes: str = "",
) -> dict[str, Any]:
    sow = {"id": sow_id.strip(), "signed_at": _now_iso()}
    if from_engagement:
        src = _require(from_engagement)
        record = create_engagement(
            motion="postsow",
            client=client or src.get("client", ""),
            owner=owner or src.get("owner", ""),
            notes=notes or f"Converted from {from_engagement}",
            sow=sow,
            primary_kit=primary_kit or src.get("primary_kit"),
        )
        record["adjacent_kits"] = list(src.get("adjacent_kits") or [])
        record["interview"] = dict(src.get("interview") or {})
        record["kit_recommendations"] = list(src.get("kit_recommendations") or [])
        record["discovery_draft"] = src.get("discovery_draft")
        record["source_engagement_id"] = from_engagement
        return save_engagement(record)
    return create_engagement(
        motion="postsow",
        client=client,
        owner=owner,
        notes=notes,
        sow=sow,
        primary_kit=primary_kit,
    )


def record_answer(
    engagement_id: str,
    *,
    process_id: str,
    question_id: str,
    answer: str,
    mark_skipped: bool = False,
) -> dict[str, Any]:
    record = _require(engagement_id)
    get_process(process_id)  # validate
    interview = dict(record.get("interview") or {})
    proc_state = dict(interview.get(process_id) or {"answers": {}})
    answers = dict(proc_state.get("answers") or {})
    answers[question_id] = {
        "text": (answer or "").strip(),
        "skipped": bool(mark_skipped),
        "recorded_at": _now_iso(),
    }
    proc_state["answers"] = answers
    proc_state["updated_at"] = _now_iso()
    interview[process_id] = proc_state
    record["interview"] = interview
    return save_engagement(record)


def get_next_interview_prompt(engagement_id: str, process_id: str) -> dict[str, Any]:
    record = _require(engagement_id)
    return next_prompt(record, process_id)


def refresh_rankings(engagement_id: str) -> dict[str, Any]:
    record = _require(engagement_id)
    policy = domain_satisfaction(record)
    if not policy["may_rank"]:
        raise ValueError(
            "domain coverage incomplete: interview or note_domain_skip for "
            + ", ".join(policy["unsatisfied_domains"])
        )
    ranked = rank_recommendations(record)
    record["kit_recommendations"] = ranked
    save_engagement(record)
    return {
        "engagement_id": engagement_id,
        "recommendations": ranked,
        "coverage": interview_coverage(record),
        "domain_policy": policy,
    }


def set_primary_kit(
    engagement_id: str,
    kit_slug: str,
    *,
    adjacent: list[str] | None = None,
) -> dict[str, Any]:
    record = _require(engagement_id)
    kit = get_kit(kit_slug)
    record["primary_kit"] = kit["slug"]
    if adjacent is not None:
        record["adjacent_kits"] = [a.strip() for a in adjacent if a.strip()]
    elif not record.get("adjacent_kits"):
        # default adjacent from same-process kits excluding primary
        adj: list[str] = []
        for process_id in (record.get("interview") or {}):
            try:
                proc = get_process(process_id)
            except InterviewCatalogError:
                continue
            for slug in proc["kit_slugs"]:
                if slug != kit["slug"] and slug not in adj:
                    adj.append(slug)
        record["adjacent_kits"] = adj[:5]
    status = kit.get("status")
    record["primary_kit_status"] = status
    record["packaged_sell_ok"] = status in {"Ready", "Draft"}
    return save_engagement(record)


def draft_discovery_pack(engagement_id: str) -> dict[str, Any]:
    record = _require(engagement_id)
    policy = domain_satisfaction(record)
    if not policy["may_draft_discovery"]:
        raise ValueError(
            "domain coverage incomplete: interview or note_domain_skip for "
            + ", ".join(policy["unsatisfied_domains"])
        )
    primary = record.get("primary_kit")
    if not primary:
        raise ValueError("set primary_kit before drafting discovery")
    kit = get_kit(primary)
    interview = record.get("interview") or {}
    process_notes: list[dict[str, Any]] = []
    for process_id, payload in interview.items():
        try:
            proc = get_process(process_id)
        except InterviewCatalogError:
            continue
        if primary not in proc["kit_slugs"] and process_id not in {"cash-app"}:
            # keep notes that map to primary or were heavily answered
            answers = (payload or {}).get("answers") or {}
            if len(answers) < 2:
                continue
        answers = (payload or {}).get("answers") or {}
        process_notes.append(
            {
                "process_id": process_id,
                "process_name": proc["process_name"],
                "domain_id": proc["domain_id"],
                "answers": answers,
            }
        )

    draft = {
        "status": "Draft",
        "generated_at": _now_iso(),
        "header": {
            "client": record.get("client"),
            "engagement_id": engagement_id,
            "primary_workflow": kit.get("name"),
            "primary_kit": primary,
            "adjacent_kits": record.get("adjacent_kits") or [],
            "deployment_manager": record.get("owner"),
            "systems_of_record": "TBD — week-2 gate",
        },
        "one_sentence_problem": "TBD — fill from interview; do not invent.",
        "recommended_mvp_wedge": kit.get("intent") or kit.get("name"),
        "kit_status": kit.get("status"),
        "controls_default": "No unattended SoR write-back",
        "interview_notes": process_notes,
        "assumption_tests": "Copy from kit doc; mark TBD where untested",
        "open_questions": [
            "Pilot users (roles, n)?",
            "SoR access path for MVP?",
            "Go/revise date?",
        ],
        "human_gate": "AIDM must verify against shadowing before Gate-ready",
    }
    record["discovery_draft"] = draft
    record["status"] = "discovery_drafted"
    return save_engagement(record)


def draft_handoff_package(
    engagement_id: str,
    *,
    build_path: str = "A",
) -> dict[str, Any]:
    record = _require(engagement_id)
    if record.get("motion") != "postsow" and not record.get("sow"):
        # allow handoff draft on postsow or after explicit sow attach
        pass
    primary = record.get("primary_kit")
    if not primary:
        raise ValueError("set primary_kit before handoff draft")
    kit = get_kit(primary)
    path = build_path.strip().upper()
    if path not in {"A", "B", "HYBRID"}:
        raise ValueError("build_path must be A, B, or Hybrid")
    path_label = {"A": "FDE", "B": "Enablement", "HYBRID": "Hybrid"}[path]
    draft = {
        "status": "Draft",
        "generated_at": _now_iso(),
        "cover": {
            "client": record.get("client"),
            "engagement_id": engagement_id,
            "build_path": path_label,
            "primary_kit": primary,
            "kit_status": kit.get("status"),
            "deployment_manager": record.get("owner"),
            "sow": record.get("sow"),
            "discovery_link": "engagement.discovery_draft",
        },
        "one_sentence_outcome": (
            f"Pilot users clear {kit.get('name')} with cited recommendations under a human gate."
        ),
        "in_scope": [
            "Kit defaults + client edit marks",
            "Evidence + human decision path",
            "Audit / Checkpoint 0 measurement contract",
        ],
        "out_of_scope": [
            {"item": "Unattended ERP/SoR write-back", "why": "Control default"},
        ],
        "acceptance_criteria_starter": [
            "Every recommendation cites sources",
            "Abstain/need-info when evidence thin",
            "No SoR mutation without human Accept/Edit path",
        ],
        "human_gate": "AIDM + build lead accept handoff before build starts",
    }
    record["handoff_draft"] = draft
    record["status"] = "handoff_drafted"
    record["build_path"] = path_label
    return save_engagement(record)


def open_checkpoint_0(engagement_id: str) -> dict[str, Any]:
    record = _require(engagement_id)
    primary = record.get("primary_kit") or "TBD"
    draft = {
        "status": "Checkpoint 0 — baseline freeze required",
        "generated_at": _now_iso(),
        "workflow": primary,
        "layers": {
            "ai_quality": "TBD — definition + source + owner",
            "user_value": "TBD — definition + source + owner",
            "business_impact": "TBD — definition + source + owner",
        },
        "exclusions": "Do not claim value without written baseline",
        "thresholds": "Scale / revise / stop — TBD with sponsor",
        "human_gate": "Freeze Checkpoint 0 before pilot claims",
    }
    record["checkpoint0_draft"] = draft
    record["status"] = "checkpoint0_open"
    return save_engagement(record)


def set_gate(
    engagement_id: str,
    gate: str,
    decision: str,
    *,
    note: str = "",
) -> dict[str, Any]:
    record = _require(engagement_id)
    gates = dict(record.get("gates") or {})
    key = gate.strip().lower()
    if key not in {"go_revise", "handoff_accepted", "checkpoint0_frozen"}:
        raise ValueError("unknown gate")
    gates[key] = {
        "decision": decision.strip(),
        "note": note.strip(),
        "at": _now_iso(),
        "by": record.get("owner"),
    }
    record["gates"] = gates
    if key == "go_revise":
        record["status"] = f"gate_{decision.strip().lower()}"
    return save_engagement(record)


def export_engagement_markdown(engagement_id: str) -> Path:
    record = _require(engagement_id)
    out_dir = REPO_ROOT / "docs" / "ocfo-practice" / "engagements"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{engagement_id}.md"
    lines = [
        f"# Engagement {engagement_id}",
        "",
        f"- Motion: `{record.get('motion')}`",
        f"- Client: {record.get('client')}",
        f"- Owner: {record.get('owner')}",
        f"- Status: {record.get('status')}",
        f"- Primary kit: `{record.get('primary_kit')}`",
        f"- Adjacent: {', '.join(f'`{k}`' for k in (record.get('adjacent_kits') or [])) or '—'}",
        "",
        "## Interview coverage",
        "",
        "```json",
        str(interview_coverage(record)),
        "```",
        "",
        "## Kit recommendations",
        "",
    ]
    for row in record.get("kit_recommendations") or []:
        lines.append(
            f"- #{row.get('rank')} `{row.get('kit_slug')}` "
            f"(score={row.get('score')}, status={row.get('kit_status')}, sell={row.get('packaged_sell')})"
        )
    lines += ["", "## Discovery draft", "", "```json", str(record.get("discovery_draft")), "```", ""]
    if record.get("handoff_draft"):
        lines += ["## Handoff draft", "", "```json", str(record.get("handoff_draft")), "```", ""]
    if record.get("checkpoint0_draft"):
        lines += ["## Checkpoint 0", "", "```json", str(record.get("checkpoint0_draft")), "```", ""]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def catalog_summary() -> dict[str, Any]:
    items = list_catalog()
    return {
        "process_count": len(items),
        "domains": sorted({i["domain_id"] for i in items}),
        "processes": items,
    }


def engagement_session_brief(engagement_id: str) -> dict[str, Any]:
    record = _require(engagement_id)
    return _session_brief(record)


def advance_interview(engagement_id: str, process_id: str | None = None) -> dict[str, Any]:
    record = _require(engagement_id)
    return _advance_interview(record, process_id=process_id)


def note_domain_skip(engagement_id: str, domain_id: str, reason: str) -> dict[str, Any]:
    record = _require(engagement_id)
    record = _note_domain_skip(record, domain_id, reason)
    return save_engagement(record)


def propose_engagement_gate(
    engagement_id: str,
    gate: str,
    decision: str,
    *,
    note: str = "",
) -> dict[str, Any]:
    record = _require(engagement_id)
    return _propose_gate(record, gate, decision, note=note)


def record_answer_with_loop(
    engagement_id: str,
    *,
    process_id: str,
    question_id: str,
    answer: str,
    mark_skipped: bool = False,
) -> dict[str, Any]:
    """Record answer and return follow-up + auto-advance next action."""
    record = record_answer(
        engagement_id,
        process_id=process_id,
        question_id=question_id,
        answer=answer,
        mark_skipped=mark_skipped,
    )
    follow = None if mark_skipped else suggest_follow_up(
        process_id=process_id,
        question_id=question_id,
        answer=answer,
    )
    if follow:
        next_action = {"status": "follow_up", "follow_up": follow}
    else:
        next_action = _advance_interview(record, process_id=process_id)
    brief = _session_brief(record)
    return {
        "engagement": record,
        "follow_up": follow,
        "next_action": next_action,
        "session_brief": {
            "coverage_pct": brief["coverage_pct"],
            "domain_policy": brief["domain_policy"],
            "guidance": brief["guidance"],
            "top_kits": brief["top_kits"][:3],
        },
    }
