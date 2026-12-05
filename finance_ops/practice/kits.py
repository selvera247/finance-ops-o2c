"""Load and query the Finance AI Deployment Manager kit registry."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

_REGISTRY_PATH = Path(__file__).resolve().parent / "kit_registry.yaml"


class KitRegistryError(RuntimeError):
    """Raised when the kit registry cannot be loaded or queried."""


@lru_cache(maxsize=1)
def load_kit_registry() -> dict[str, Any]:
    path = _REGISTRY_PATH
    if not path.is_file():
        raise KitRegistryError(f"missing kit registry: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "kits" not in data:
        raise KitRegistryError("kit registry missing kits list")
    if not isinstance(data["kits"], list) or not data["kits"]:
        raise KitRegistryError("kit registry kits list empty")
    return data


def list_kits(
    *,
    domain: str | None = None,
    status: str | None = None,
) -> list[dict[str, Any]]:
    """Return kit summaries, optionally filtered by domain and/or status."""
    kits = list(load_kit_registry()["kits"])
    if domain:
        d = domain.strip().lower()
        kits = [k for k in kits if str(k.get("domain", "")).lower() == d]
    if status:
        s = status.strip().lower()
        kits = [k for k in kits if str(k.get("status", "")).lower() == s]
    return [
        {
            "slug": k.get("slug"),
            "name": k.get("name"),
            "domain": k.get("domain"),
            "status": k.get("status"),
            "path_default": k.get("path_default"),
            "doc": k.get("doc"),
            "intent": k.get("intent"),
        }
        for k in kits
    ]


def get_kit(slug: str) -> dict[str, Any]:
    """Return one kit by slug or raise KitRegistryError."""
    key = (slug or "").strip().lower()
    if not key:
        raise KitRegistryError("slug required")
    for kit in load_kit_registry()["kits"]:
        if str(kit.get("slug", "")).lower() == key:
            return dict(kit)
    raise KitRegistryError(f"unknown kit slug: {slug}")


def list_engagement_spine() -> list[dict[str, Any]]:
    """Return meta spine kits in canonical engagement order."""
    reg = load_kit_registry()
    spine_slugs = [str(s) for s in reg.get("spine") or []]
    by_slug = {str(k.get("slug")): k for k in reg["kits"]}
    out: list[dict[str, Any]] = []
    for slug in spine_slugs:
        kit = by_slug.get(slug)
        if kit:
            out.append(dict(kit))
    return out
