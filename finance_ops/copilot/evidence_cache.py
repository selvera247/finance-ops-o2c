"""Short-TTL process cache for EvidencePack dumps (case open / investigate).

Invalidated on TTL expiry. Investigate seeds the cache so a follow-up
GET /evidence does not rebuild remittance/email packs. Backed by the shared
``TtlLruCache`` implementation (dedicated instance; Copilot TTL env only).
"""

from __future__ import annotations

import os
from typing import Any

from finance_ops.copilot.config import copilot_email_evidence_enabled
from finance_ops.runtime.cache import TtlLruCache

_TTL = float(os.getenv("COPILOT_EVIDENCE_CACHE_TTL_SEC", "45") or "45")
_MAX_ENTRIES = max(8, int(os.getenv("COPILOT_EVIDENCE_CACHE_MAX", "128") or "128"))

# Dedicated cache — do not share with AR queue DEFAULT_CACHE.
# Ignore FINANCE_OPS_CACHE_DISABLED so only COPILOT_EVIDENCE_CACHE_TTL_SEC gates us.
_CACHE = TtlLruCache(max_entries=_MAX_ENTRIES)
_CACHE.disabled = False

# Once-per-case evidence_retrieved audit until invalidate (cuts GET miss RMW).
_EVIDENCE_AUDITED: set[str] = set()


def _retriever_version() -> str:
    # Lazy import avoids circular import with investigate seeding this cache.
    from finance_ops.copilot.investigate import RETRIEVER_VERSION

    return RETRIEVER_VERSION


def _key(case_id: str, actor: str) -> str:
    return "|".join(
        (
            "ev",
            case_id,
            actor or "api",
            "1" if copilot_email_evidence_enabled() else "0",
            _retriever_version(),
        )
    )


def get_cached_evidence(case_id: str, *, actor: str = "api") -> dict[str, Any] | None:
    if _TTL <= 0:
        return None
    return _CACHE.get(_key(case_id, actor))


def cache_evidence_pack(
    case_id: str,
    *,
    actor: str,
    pack: dict[str, Any],
) -> None:
    if _TTL <= 0:
        return
    _CACHE.set(_key(case_id, actor), pack, _TTL)


def invalidate_evidence(case_id: str | None = None) -> None:
    if case_id is None:
        _CACHE.clear()
        _EVIDENCE_AUDITED.clear()
        return
    _CACHE.invalidate_prefix(f"ev|{case_id}|")
    _EVIDENCE_AUDITED.discard(case_id)


def mark_evidence_audited(case_id: str) -> bool:
    """Return True if this is the first audit mark since last invalidate."""
    if case_id in _EVIDENCE_AUDITED:
        return False
    _EVIDENCE_AUDITED.add(case_id)
    return True


def cache_stats() -> dict[str, Any]:
    return {
        "entries": _CACHE.stats()["size"],
        "ttl_sec": _TTL,
        "max_entries": _MAX_ENTRIES,
    }
