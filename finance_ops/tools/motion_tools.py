"""AIDM motion tools — pre-sales interview + post-SOW kickoff (draft only)."""

from __future__ import annotations

from typing import Any

from finance_ops.lib.evidence import record_evidence
from finance_ops.practice import engagements as eng
from finance_ops.practice import interview as inv
from finance_ops.practice import motions as mot


def _ok(action: str, agent: str, inputs: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    evidence = record_evidence(
        agent=agent,
        action=action,
        inputs=inputs,
        outputs={"engagement_id": payload.get("engagement_id") or payload.get("status")},
        sources=["practice:motions", "practice:interview_catalog"],
    )
    return {"status": "ok", "evidence_id": evidence["evidence_id"], **payload}


def _err(exc: Exception) -> dict[str, Any]:
    return {"status": "error", "error": str(exc)}


def start_presales_engagement(client: str, owner: str, notes: str = "") -> dict[str, Any]:
    """Open Motion A — pre-sales OCFO interview engagement."""
    try:
        record = mot.start_presales(client=client, owner=owner, notes=notes)
        return _ok(
            "start_presales_engagement",
            "discovery_agent",
            {"client": client, "owner": owner},
            {"engagement": record, "engagement_id": record["engagement_id"]},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def start_postsow_engagement(
    client: str,
    owner: str,
    sow_id: str,
    primary_kit: str = "",
    from_engagement: str = "",
    notes: str = "",
) -> dict[str, Any]:
    """Open Motion B — post-SOW kickoff engagement (optionally convert pre-sales)."""
    try:
        record = mot.start_postsow(
            client=client,
            owner=owner,
            sow_id=sow_id,
            primary_kit=primary_kit or None,
            from_engagement=from_engagement or None,
            notes=notes,
        )
        return _ok(
            "start_postsow_engagement",
            "handoff_agent",
            {"client": client, "sow_id": sow_id, "from_engagement": from_engagement or None},
            {"engagement": record, "engagement_id": record["engagement_id"]},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def list_interview_catalog(domain: str = "") -> dict[str, Any]:
    """List OCFO processes to interview (o2c / close / p2p)."""
    try:
        items = inv.list_catalog(domain=domain or None)
        evidence = record_evidence(
            agent="discovery_agent",
            action="list_interview_catalog",
            inputs={"domain": domain or None},
            outputs={"count": len(items)},
            sources=["practice:interview_catalog"],
        )
        return {
            "status": "ok",
            "count": len(items),
            "processes": items,
            "cross_cutting_prompts": inv.cross_cutting_prompts(),
            "evidence_id": evidence["evidence_id"],
        }
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def next_interview_prompt(engagement_id: str, process_id: str) -> dict[str, Any]:
    """Return the next unanswered interview prompt for a process."""
    try:
        prompt = mot.get_next_interview_prompt(engagement_id, process_id)
        return _ok(
            "next_interview_prompt",
            "discovery_agent",
            {"engagement_id": engagement_id, "process_id": process_id},
            {"engagement_id": engagement_id, "prompt": prompt},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def record_interview_answer(
    engagement_id: str,
    process_id: str,
    question_id: str,
    answer: str,
    mark_skipped: bool = False,
) -> dict[str, Any]:
    """Capture one interview answer; returns follow-up or auto-advance next_action."""
    try:
        result = mot.record_answer_with_loop(
            engagement_id,
            process_id=process_id,
            question_id=question_id,
            answer=answer,
            mark_skipped=mark_skipped,
        )
        return _ok(
            "record_interview_answer",
            "discovery_agent",
            {"engagement_id": engagement_id, "process_id": process_id, "question_id": question_id},
            {
                "engagement_id": engagement_id,
                "engagement": result["engagement"],
                "follow_up": result["follow_up"],
                "next_action": result["next_action"],
                "session_brief": result["session_brief"],
            },
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def engagement_session_brief(engagement_id: str) -> dict[str, Any]:
    """Agent-led session brief: coverage, domain gaps, top kits, next_action."""
    try:
        brief = mot.engagement_session_brief(engagement_id)
        return _ok(
            "engagement_session_brief",
            "discovery_agent",
            {"engagement_id": engagement_id},
            {"engagement_id": engagement_id, "brief": brief},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def advance_interview(engagement_id: str, process_id: str = "") -> dict[str, Any]:
    """Auto-select next interview question (optionally bound to process_id)."""
    try:
        action = mot.advance_interview(engagement_id, process_id=process_id or None)
        return _ok(
            "advance_interview",
            "discovery_agent",
            {"engagement_id": engagement_id, "process_id": process_id or None},
            {"engagement_id": engagement_id, "next_action": action},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def suggest_follow_up(process_id: str, question_id: str, answer: str) -> dict[str, Any]:
    """Return a follow-up prompt if the answer is thin; else needed=false."""
    try:
        from finance_ops.practice.agent_loop import suggest_follow_up as _sf

        follow = _sf(process_id=process_id, question_id=question_id, answer=answer)
        evidence = record_evidence(
            agent="discovery_agent",
            action="suggest_follow_up",
            inputs={"process_id": process_id, "question_id": question_id},
            outputs={"needed": bool(follow)},
            sources=["practice:agent_loop"],
        )
        return {
            "status": "ok",
            "follow_up": follow,
            "needed": bool(follow),
            "evidence_id": evidence["evidence_id"],
        }
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def note_domain_skip(engagement_id: str, domain_id: str, reason: str) -> dict[str, Any]:
    """Skip an OCFO domain (o2c|close|p2p) with an explicit reason before rank/draft."""
    try:
        record = mot.note_domain_skip(engagement_id, domain_id, reason)
        return _ok(
            "note_domain_skip",
            "discovery_agent",
            {"engagement_id": engagement_id, "domain_id": domain_id},
            {"engagement_id": engagement_id, "domain_skips": record.get("domain_skips"), "engagement": record},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def propose_engagement_gate(
    engagement_id: str,
    gate: str,
    decision: str,
    note: str = "",
) -> dict[str, Any]:
    """Propose a gate decision without applying it (soft autonomy)."""
    try:
        proposal = mot.propose_engagement_gate(engagement_id, gate, decision, note=note)
        return _ok(
            "propose_engagement_gate",
            "controls_agent",
            {"engagement_id": engagement_id, "gate": gate, "decision": decision},
            {"engagement_id": engagement_id, "proposal": proposal},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def rank_kit_recommendations(engagement_id: str) -> dict[str, Any]:
    """Rank kit recommendations from interview coverage + pain signals + maturity."""
    try:
        result = mot.refresh_rankings(engagement_id)
        return _ok(
            "rank_kit_recommendations",
            "discovery_agent",
            {"engagement_id": engagement_id},
            result,
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def set_engagement_primary_kit(
    engagement_id: str,
    kit_slug: str,
    adjacent_kits: str = "",
) -> dict[str, Any]:
    """Set primary (and optional comma-separated adjacent) kit slug(s)."""
    try:
        adjacent = [x.strip() for x in adjacent_kits.split(",") if x.strip()] or None
        record = mot.set_primary_kit(engagement_id, kit_slug, adjacent=adjacent)
        return _ok(
            "set_engagement_primary_kit",
            "discovery_agent",
            {"engagement_id": engagement_id, "kit_slug": kit_slug},
            {"engagement_id": engagement_id, "engagement": record},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def draft_discovery_pack(engagement_id: str) -> dict[str, Any]:
    """Draft discovery pack from interview + primary kit (human must verify)."""
    try:
        record = mot.draft_discovery_pack(engagement_id)
        return _ok(
            "draft_discovery_pack",
            "discovery_agent",
            {"engagement_id": engagement_id},
            {"engagement_id": engagement_id, "discovery_draft": record.get("discovery_draft")},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def draft_handoff_package(engagement_id: str, build_path: str = "A") -> dict[str, Any]:
    """Draft DM→FDE/Enablement handoff (Path A / B / Hybrid)."""
    try:
        record = mot.draft_handoff_package(engagement_id, build_path=build_path)
        return _ok(
            "draft_handoff_package",
            "handoff_agent",
            {"engagement_id": engagement_id, "build_path": build_path},
            {"engagement_id": engagement_id, "handoff_draft": record.get("handoff_draft")},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def open_checkpoint_0(engagement_id: str) -> dict[str, Any]:
    """Open Checkpoint 0 baseline scaffold (no invented metrics)."""
    try:
        record = mot.open_checkpoint_0(engagement_id)
        return _ok(
            "open_checkpoint_0",
            "value_agent",
            {"engagement_id": engagement_id},
            {"engagement_id": engagement_id, "checkpoint0_draft": record.get("checkpoint0_draft")},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def set_engagement_gate(
    engagement_id: str,
    gate: str,
    decision: str,
    note: str = "",
) -> dict[str, Any]:
    """Record human gate: go_revise | handoff_accepted | checkpoint0_frozen."""
    try:
        record = mot.set_gate(engagement_id, gate, decision, note=note)
        return _ok(
            "set_engagement_gate",
            "controls_agent",
            {"engagement_id": engagement_id, "gate": gate, "decision": decision},
            {"engagement_id": engagement_id, "gates": record.get("gates"), "status": record.get("status")},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def get_engagement(engagement_id: str) -> dict[str, Any]:
    """Load engagement record."""
    try:
        record = eng.load_engagement(engagement_id)
        if not record:
            return {"status": "error", "error": f"unknown engagement: {engagement_id}"}
        return _ok(
            "get_engagement",
            "discovery_agent",
            {"engagement_id": engagement_id},
            {"engagement_id": engagement_id, "engagement": record},
        )
    except Exception as exc:  # noqa: BLE001
        return _err(exc)


def list_engagements(motion: str = "", limit: int = 20) -> dict[str, Any]:
    """List recent engagements (optional motion filter: presales|postsow)."""
    try:
        rows = eng.list_engagements(motion=motion or None, limit=limit)
        evidence = record_evidence(
            agent="discovery_agent",
            action="list_engagements",
            inputs={"motion": motion or None, "limit": limit},
            outputs={"count": len(rows)},
            sources=["practice:engagements"],
        )
        return {"status": "ok", "count": len(rows), "engagements": rows, "evidence_id": evidence["evidence_id"]}
    except Exception as exc:  # noqa: BLE001
        return _err(exc)
