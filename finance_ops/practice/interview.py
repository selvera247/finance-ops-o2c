"""OCFO interview catalog loaders and ranking helpers."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

from finance_ops.practice.kits import get_kit, list_kits

_CATALOG_PATH = Path(__file__).resolve().parent / "interview_catalog.yaml"


class InterviewCatalogError(RuntimeError):
    pass


@lru_cache(maxsize=1)
def load_interview_catalog() -> dict[str, Any]:
    if not _CATALOG_PATH.is_file():
        raise InterviewCatalogError(f"missing catalog: {_CATALOG_PATH}")
    data = yaml.safe_load(_CATALOG_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "domains" not in data:
        raise InterviewCatalogError("invalid interview catalog")
    return data


def list_catalog(*, domain: str | None = None) -> list[dict[str, Any]]:
    domains = load_interview_catalog()["domains"]
    out: list[dict[str, Any]] = []
    for d in domains:
        if domain and str(d.get("id", "")).lower() != domain.strip().lower():
            continue
        for p in d.get("processes") or []:
            out.append(
                {
                    "domain_id": d.get("id"),
                    "domain_name": d.get("name"),
                    "process_id": p.get("id"),
                    "process_name": p.get("name"),
                    "kit_slugs": list(p.get("kit_slugs") or []),
                    "prompt_count": len(p.get("prompts") or []),
                }
            )
    return out


def get_process(process_id: str) -> dict[str, Any]:
    key = process_id.strip().lower()
    for d in load_interview_catalog()["domains"]:
        for p in d.get("processes") or []:
            if str(p.get("id", "")).lower() == key:
                return {
                    "domain_id": d.get("id"),
                    "domain_name": d.get("name"),
                    "process_id": p.get("id"),
                    "process_name": p.get("name"),
                    "kit_slugs": list(p.get("kit_slugs") or []),
                    "prompts": list(p.get("prompts") or []),
                }
    raise InterviewCatalogError(f"unknown process_id: {process_id}")


def cross_cutting_prompts() -> list[str]:
    return list(load_interview_catalog().get("cross_cutting_prompts") or [])


def next_prompt(engagement: dict[str, Any], process_id: str) -> dict[str, Any]:
    proc = get_process(process_id)
    answers = (engagement.get("interview") or {}).get(process_id) or {}
    answered = answers.get("answers") or {}
    for idx, prompt in enumerate(proc["prompts"]):
        key = f"q{idx + 1}"
        if key not in answered:
            return {
                "process_id": process_id,
                "process_name": proc["process_name"],
                "domain_id": proc["domain_id"],
                "question_id": key,
                "prompt": prompt,
                "remaining": sum(1 for i, _ in enumerate(proc["prompts"]) if f"q{i + 1}" not in answered),
                "kit_slugs": proc["kit_slugs"],
            }
    return {
        "process_id": process_id,
        "process_name": proc["process_name"],
        "domain_id": proc["domain_id"],
        "question_id": None,
        "prompt": None,
        "remaining": 0,
        "kit_slugs": proc["kit_slugs"],
        "status": "complete",
    }


def _pain_score(text: str) -> int:
    t = (text or "").lower()
    score = 0
    for token in (
        "manual",
        "hours",
        "backlog",
        "exception",
        "no api",
        "spreadsheet",
        "rework",
        "delay",
        "pain",
        "stuck",
        "unclear",
    ):
        if token in t:
            score += 1
    return score


def rank_recommendations(engagement: dict[str, Any]) -> list[dict[str, Any]]:
    """Rank kit slugs from interview coverage + pain language + kit maturity."""
    interview = engagement.get("interview") or {}
    scores: dict[str, dict[str, Any]] = {}

    for process_id, payload in interview.items():
        try:
            proc = get_process(process_id)
        except InterviewCatalogError:
            continue
        answers = (payload or {}).get("answers") or {}
        if not answers:
            continue
        joined = " ".join(str(v) for v in answers.values())
        pain = _pain_score(joined)
        coverage = len(answers)
        for slug in proc["kit_slugs"]:
            entry = scores.setdefault(
                slug,
                {
                    "kit_slug": slug,
                    "score": 0.0,
                    "processes": [],
                    "pain_hits": 0,
                    "answer_count": 0,
                },
            )
            entry["processes"].append(process_id)
            entry["pain_hits"] += pain
            entry["answer_count"] += coverage
            entry["score"] += coverage * 1.0 + pain * 2.0

    # Maturity boost / soft-sell penalty
    for slug, entry in scores.items():
        try:
            kit = get_kit(slug)
            status = str(kit.get("status", "Stub"))
            entry["kit_status"] = status
            entry["kit_name"] = kit.get("name")
            if status == "Ready":
                entry["score"] += 5.0
            elif status == "Draft":
                entry["score"] += 2.0
            else:
                entry["score"] += 0.5
                entry["packaged_sell"] = False
            if status == "Ready":
                entry["packaged_sell"] = True
            elif status == "Draft":
                entry["packaged_sell"] = "soft"
            else:
                entry["packaged_sell"] = False
        except Exception:  # noqa: BLE001
            entry["kit_status"] = "unknown"
            entry["packaged_sell"] = False

    ranked = sorted(scores.values(), key=lambda x: (-float(x["score"]), x["kit_slug"]))
    for i, row in enumerate(ranked, 1):
        row["rank"] = i
        row["processes"] = sorted(set(row["processes"]))
    return ranked


def interview_coverage(engagement: dict[str, Any]) -> dict[str, Any]:
    catalog = list_catalog()
    interview = engagement.get("interview") or {}
    by_domain: dict[str, dict[str, Any]] = {}
    for item in catalog:
        d = item["domain_id"]
        bucket = by_domain.setdefault(
            d,
            {"domain_id": d, "domain_name": item["domain_name"], "processes": 0, "started": 0, "complete": 0},
        )
        bucket["processes"] += 1
        payload = interview.get(item["process_id"]) or {}
        answers = payload.get("answers") or {}
        if answers:
            bucket["started"] += 1
            proc = get_process(item["process_id"])
            if len(answers) >= len(proc["prompts"]):
                bucket["complete"] += 1
    return {
        "domains": list(by_domain.values()),
        "processes_total": len(catalog),
        "processes_started": sum(1 for p in catalog if (interview.get(p["process_id"]) or {}).get("answers")),
        "cross_cutting": cross_cutting_prompts(),
    }
