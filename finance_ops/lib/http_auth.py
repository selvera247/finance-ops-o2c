"""Shared HTTP write / governance auth helpers.

Extracted from ``serving`` so routers (e.g. Copilot) can gate mutating
routes without importing the FastAPI app module (avoids circular imports).
"""

from __future__ import annotations

import hmac
import os
from typing import Any

from fastapi import HTTPException


def bearer_or_header_token(
    authorization: str | None,
    header_token: str | None,
) -> str:
    provided = (header_token or "").strip()
    if provided:
        return provided
    if authorization:
        auth = authorization.strip()
        if auth.lower().startswith("bearer "):
            return auth[7:].strip()
    return ""


def write_token_expected() -> str:
    """API write token; falls back to governance token if only that is set."""
    return (
        os.getenv("FINANCE_OPS_API_TOKEN", "").strip()
        or os.getenv("FINANCE_OPS_GOVERNANCE_TOKEN", "").strip()
    )


def writes_locked() -> bool:
    """Lock mutating routes on Cloud Run, or when explicitly enabled / token set."""
    if os.getenv("FINANCE_OPS_LOCK_WRITES", "").lower() in {"1", "true", "yes"}:
        return True
    if write_token_expected():
        return True
    # Cloud Run always sets K_SERVICE — fail closed for free-wedge demos.
    if os.getenv("K_SERVICE", "").strip():
        return True
    return False


def write_auth_status() -> dict[str, Any]:
    locked = writes_locked()
    return {
        "writes_locked": locked,
        "token_configured": bool(write_token_expected()),
        "free_tier": "visibility",
        "hint": (
            "Free: GET /leakage (self-serve upload), GET /v1/ar/*, suggest/aging, "
            "POST /v1/ar/free_visibility (cash) or /v1/ar/free_leakage (sold vs invoiced). "
            "Mutating routes need Authorization: Bearer <FINANCE_OPS_API_TOKEN>"
            if locked
            else "local/dev: writes open (set FINANCE_OPS_API_TOKEN or LOCK_WRITES=1)"
        ),
    }


def require_governance_token(
    authorization: str | None = None,
    x_governance_token: str | None = None,
) -> None:
    """Fail closed: sweep/revoke HTTP routes need FINANCE_OPS_GOVERNANCE_TOKEN."""
    expected = os.getenv("FINANCE_OPS_GOVERNANCE_TOKEN", "").strip()
    if not expected:
        raise HTTPException(
            status_code=503,
            detail="governance token not configured (FINANCE_OPS_GOVERNANCE_TOKEN)",
        )
    provided = bearer_or_header_token(authorization, x_governance_token)
    if not provided or not hmac.compare_digest(provided, expected):
        raise HTTPException(status_code=401, detail="unauthorized governance call")


def require_write_token(
    authorization: str | None = None,
    x_api_token: str | None = None,
) -> None:
    """Gate paid/ops mutating routes (HITL apply, sync, triage, bootstrap).

    - Token set or Cloud Run (K_SERVICE) or FINANCE_OPS_LOCK_WRITES → require auth
    - Local/dev with no token and no lock → allow (pytest / uvicorn smoke)
    """
    if not writes_locked():
        return
    expected = write_token_expected()
    if not expected:
        raise HTTPException(
            status_code=503,
            detail=(
                "write auth not configured — set FINANCE_OPS_API_TOKEN "
                "(or FINANCE_OPS_GOVERNANCE_TOKEN) on Cloud Run"
            ),
        )
    provided = bearer_or_header_token(authorization, x_api_token)
    if not provided or not hmac.compare_digest(provided, expected):
        raise HTTPException(
            status_code=401,
            detail=(
                "unauthorized write — free tier is read/suggest only; "
                "send Authorization: Bearer <token> or X-API-Token"
            ),
        )


# Back-compat aliases used by tests that imported private serving helpers.
_bearer_or_header_token = bearer_or_header_token
_write_token_expected = write_token_expected
_writes_locked = writes_locked
_require_governance_token = require_governance_token
_require_write_token = require_write_token
