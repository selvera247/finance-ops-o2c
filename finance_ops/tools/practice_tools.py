"""Read-only practice tools for Deployment Manager engagement agents."""

from __future__ import annotations

from typing import Any

from finance_ops.lib.evidence import record_evidence
from finance_ops.practice.kits import (
    KitRegistryError,
    get_kit as _get_kit,
    list_engagement_spine as _list_spine,
    list_kits as _list_kits,
)


def list_kits(domain: str = "", status: str = "") -> dict[str, Any]:
    """List kits from the Deployment Manager registry (optional domain/status filters)."""
    try:
        kits = _list_kits(
            domain=domain or None,
            status=status or None,
        )
        evidence = record_evidence(
            agent="discovery_agent",
            action="list_kits",
            inputs={"domain": domain or None, "status": status or None},
            outputs={"count": len(kits)},
            sources=["practice:kit_registry"],
        )
        return {
            "status": "ok",
            "count": len(kits),
            "kits": kits,
            "evidence_id": evidence["evidence_id"],
        }
    except KitRegistryError as exc:
        return {"status": "error", "error": str(exc)}


def get_kit(slug: str) -> dict[str, Any]:
    """Fetch one kit by slug (includes intent, path, doc, maturity)."""
    try:
        kit = _get_kit(slug)
        evidence = record_evidence(
            agent="discovery_agent",
            action="get_kit",
            inputs={"slug": slug},
            outputs={"slug": kit.get("slug"), "status": kit.get("status")},
            sources=["practice:kit_registry", f"kit:{kit.get('slug')}"],
        )
        return {"status": "ok", "kit": kit, "evidence_id": evidence["evidence_id"]}
    except KitRegistryError as exc:
        return {"status": "error", "error": str(exc)}


def list_engagement_spine() -> dict[str, Any]:
    """List meta spine kits in Discover → Gate → Handoff → Value order."""
    try:
        spine = _list_spine()
        evidence = record_evidence(
            agent="handoff_agent",
            action="list_engagement_spine",
            inputs={},
            outputs={"count": len(spine)},
            sources=["practice:kit_registry", "practice:spine"],
        )
        return {
            "status": "ok",
            "count": len(spine),
            "spine": spine,
            "evidence_id": evidence["evidence_id"],
        }
    except KitRegistryError as exc:
        return {"status": "error", "error": str(exc)}
