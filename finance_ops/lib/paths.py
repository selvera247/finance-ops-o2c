"""Repo path constants for finance_ops modules.

``REPO_ROOT`` / ``DATA_DIR`` are re-exported from ``data_plane.config`` so path
roots cannot drift between the data plane and agent packages.
"""

from __future__ import annotations

from pathlib import Path

from data_plane.config import DATA_DIR, REPO_ROOT

EVIDENCE_DIR = REPO_ROOT / ".evidence"


def ensure_evidence_dir() -> Path:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    return EVIDENCE_DIR
