"""Gold-set loader for live-coach segment evals."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

DEFAULT_GOLD = Path(__file__).resolve().parent / "gold.yaml"


@dataclass
class SegmentExpect:
    domain_id: str | None = None
    process_id: str | None = None
    question_id: str | None = None
    accept_process_ids: list[str] = field(default_factory=list)
    accept_question_ids: list[str] = field(default_factory=list)
    kind: str | None = None
    writes_engagement: bool = False
    require_caution: bool = False


@dataclass
class CommitAfter:
    process_id: str
    question_id: str
    answer: str


@dataclass
class Segment:
    id: str
    window: str
    expect: SegmentExpect
    seed_answers: list[CommitAfter] = field(default_factory=list)
    commit_after: list[CommitAfter] = field(default_factory=list)


@dataclass
class Scenario:
    id: str
    client: str
    notes: str
    segments: list[Segment]


@dataclass
class GoldSet:
    version: str
    targets: dict[str, float]
    scenarios: list[Scenario]
    path: Path


def _commits(raw: list[dict[str, Any]] | None) -> list[CommitAfter]:
    out: list[CommitAfter] = []
    for row in raw or []:
        out.append(
            CommitAfter(
                process_id=str(row["process_id"]),
                question_id=str(row["question_id"]),
                answer=str(row.get("answer") or "").strip(),
            )
        )
    return out


def _expect(raw: dict[str, Any]) -> SegmentExpect:
    return SegmentExpect(
        domain_id=(str(raw["domain_id"]) if raw.get("domain_id") else None),
        process_id=(str(raw["process_id"]) if raw.get("process_id") else None),
        question_id=(str(raw["question_id"]) if raw.get("question_id") else None),
        accept_process_ids=[str(x) for x in (raw.get("accept_process_ids") or [])],
        accept_question_ids=[str(x) for x in (raw.get("accept_question_ids") or [])],
        kind=(str(raw["kind"]) if raw.get("kind") else None),
        writes_engagement=bool(raw.get("writes_engagement", False)),
        require_caution=bool(raw.get("require_caution", False)),
    )


def load_gold(path: Path | None = None) -> GoldSet:
    gold_path = path or DEFAULT_GOLD
    data = yaml.safe_load(gold_path.read_text(encoding="utf-8"))
    scenarios: list[Scenario] = []
    for sc in data.get("scenarios") or []:
        segs: list[Segment] = []
        for seg in sc.get("segments") or []:
            segs.append(
                Segment(
                    id=str(seg["id"]),
                    window=str(seg.get("window") or "").strip(),
                    expect=_expect(dict(seg.get("expect") or {})),
                    seed_answers=_commits(seg.get("seed_answers")),
                    commit_after=_commits(seg.get("commit_after")),
                )
            )
        scenarios.append(
            Scenario(
                id=str(sc["id"]),
                client=str(sc.get("client") or "EvalCo"),
                notes=str(sc.get("notes") or ""),
                segments=segs,
            )
        )
    return GoldSet(
        version=str(data.get("version") or "live-coach-gold"),
        targets={str(k): float(v) for k, v in (data.get("targets") or {}).items()},
        scenarios=scenarios,
        path=gold_path,
    )
