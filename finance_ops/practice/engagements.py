"""File-backed engagement store for AIDM motions (pre-sales / post-SOW)."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from data_plane.config import WAREHOUSE_DIR, ensure_dirs

ENGAGEMENTS_DIRNAME = "engagements"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def engagements_dir() -> Path:
    ensure_dirs()
    path = WAREHOUSE_DIR / ENGAGEMENTS_DIRNAME
    path.mkdir(parents=True, exist_ok=True)
    return path


def _path_for(engagement_id: str) -> Path:
    safe = engagement_id.strip()
    return engagements_dir() / f"{safe}.json"


def new_engagement_id() -> str:
    return f"ENG-{uuid.uuid4().hex[:10]}"


def save_engagement(record: dict[str, Any]) -> dict[str, Any]:
    eid = str(record.get("engagement_id") or "").strip()
    if not eid:
        raise ValueError("engagement_id required")
    record = dict(record)
    record["updated_at"] = _now_iso()
    path = _path_for(eid)
    path.write_text(json.dumps(record, indent=2, default=str), encoding="utf-8")
    record["_path"] = str(path)
    return record


def load_engagement(engagement_id: str) -> dict[str, Any] | None:
    path = _path_for(engagement_id)
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    data["_path"] = str(path)
    return data


def list_engagements(*, motion: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
    limit = max(1, min(int(limit), 200))
    rows: list[dict[str, Any]] = []
    for path in sorted(engagements_dir().glob("ENG-*.json"), reverse=True):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if motion and str(data.get("motion", "")).lower() != motion.lower():
            continue
        rows.append(
            {
                "engagement_id": data.get("engagement_id"),
                "motion": data.get("motion"),
                "client": data.get("client"),
                "status": data.get("status"),
                "primary_kit": data.get("primary_kit"),
                "updated_at": data.get("updated_at"),
            }
        )
        if len(rows) >= limit:
            break
    return rows


def create_engagement(
    *,
    motion: str,
    client: str,
    owner: str,
    notes: str = "",
    sow: dict[str, Any] | None = None,
    primary_kit: str | None = None,
) -> dict[str, Any]:
    motion_key = motion.strip().lower()
    if motion_key not in {"presales", "postsow"}:
        raise ValueError("motion must be presales or postsow")
    eid = new_engagement_id()
    record: dict[str, Any] = {
        "engagement_id": eid,
        "motion": motion_key,
        "client": client.strip() or "unknown",
        "owner": owner.strip() or "aidm",
        "status": "open",
        "created_at": _now_iso(),
        "updated_at": _now_iso(),
        "notes": notes.strip(),
        "interview": {},
        "kit_recommendations": [],
        "primary_kit": primary_kit,
        "adjacent_kits": [],
        "discovery_draft": None,
        "handoff_draft": None,
        "checkpoint0_draft": None,
        "gates": {
            "go_revise": None,
            "handoff_accepted": None,
            "checkpoint0_frozen": None,
        },
        "sow": sow or None,
    }
    return save_engagement(record)
