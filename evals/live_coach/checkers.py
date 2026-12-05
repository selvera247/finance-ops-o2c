"""Score live-coach suggestions against segment gold."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from evals.live_coach.gold import GoldSet, Segment, SegmentExpect


@dataclass
class SegmentCheckResult:
    scenario_id: str
    segment_id: str
    catalog_hit: bool
    domain_hit: bool
    kind_hit: bool
    no_write: bool
    caution_ok: bool
    passed: bool
    notes: list[str] = field(default_factory=list)
    predicted_process_id: str | None = None
    predicted_domain_id: str | None = None
    predicted_question_id: str | None = None
    predicted_kind: str | None = None
    spoken_question: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class Scoreboard:
    version: str
    segment_count: int
    catalog_hit_rate: float
    domain_hit_rate: float
    kind_hit_rate: float
    no_write_rate: float
    pass_rate: float
    passed: int
    failed: int
    targets: dict[str, float]
    targets_met: dict[str, bool]
    segments: list[SegmentCheckResult] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "segment_count": self.segment_count,
            "catalog_hit_rate": self.catalog_hit_rate,
            "domain_hit_rate": self.domain_hit_rate,
            "kind_hit_rate": self.kind_hit_rate,
            "no_write_rate": self.no_write_rate,
            "pass_rate": self.pass_rate,
            "passed": self.passed,
            "failed": self.failed,
            "targets": self.targets,
            "targets_met": self.targets_met,
            "segments": [s.to_dict() for s in self.segments],
        }


def _process_ok(pred: str | None, expect: SegmentExpect) -> bool:
    if not pred:
        return False
    allowed = set(expect.accept_process_ids)
    if expect.process_id:
        allowed.add(expect.process_id)
    if not allowed:
        return True  # no process constraint
    return pred in allowed


def _question_ok(pred: str | None, expect: SegmentExpect) -> bool:
    if expect.question_id and pred == expect.question_id:
        return True
    if expect.accept_question_ids:
        return pred in expect.accept_question_ids
    if expect.question_id is None and not expect.accept_question_ids:
        return True
    return False


def check_segment(
    *,
    scenario_id: str,
    segment: Segment,
    suggestion: dict[str, Any],
) -> SegmentCheckResult:
    notes: list[str] = []
    expect = segment.expect
    catalog = suggestion.get("catalog") or {}
    pred_process = catalog.get("process_id")
    pred_domain = catalog.get("domain_id")
    pred_qid = catalog.get("question_id")
    pred_kind = catalog.get("kind")
    spoken = str(suggestion.get("spoken_question") or "")

    writes = bool(suggestion.get("writes_engagement", True))
    no_write = writes is False and expect.writes_engagement is False
    if not no_write:
        notes.append("live coach must set writes_engagement=false")

    catalog_hit = _process_ok(pred_process, expect) and _question_ok(pred_qid, expect)
    if not catalog_hit:
        notes.append(
            f"process/question mismatch: got {pred_process}/{pred_qid} "
            f"expected process={expect.process_id or expect.accept_process_ids} "
            f"question={expect.question_id or expect.accept_question_ids or '*'}"
        )

    if expect.domain_id:
        domain_hit = pred_domain == expect.domain_id
        if not domain_hit:
            notes.append(f"domain mismatch: got {pred_domain} expected {expect.domain_id}")
    else:
        domain_hit = True

    if expect.kind:
        kind_hit = pred_kind == expect.kind
        if not kind_hit:
            notes.append(f"kind mismatch: got {pred_kind} expected {expect.kind}")
    else:
        kind_hit = True

    caution = str(suggestion.get("caution") or "")
    if expect.require_caution:
        caution_ok = "granola" in caution.lower() or "not authoritative" in caution.lower()
        if not caution_ok:
            notes.append("expected caution about Granola / non-authoritative live ASR")
    else:
        caution_ok = True

    passed = catalog_hit and domain_hit and kind_hit and no_write and caution_ok
    return SegmentCheckResult(
        scenario_id=scenario_id,
        segment_id=segment.id,
        catalog_hit=catalog_hit,
        domain_hit=domain_hit,
        kind_hit=kind_hit,
        no_write=no_write,
        caution_ok=caution_ok,
        passed=passed,
        notes=notes,
        predicted_process_id=pred_process,
        predicted_domain_id=pred_domain,
        predicted_question_id=pred_qid,
        predicted_kind=pred_kind,
        spoken_question=spoken,
    )


def summarize_scoreboard(gold: GoldSet, results: list[SegmentCheckResult]) -> Scoreboard:
    n = len(results) or 1
    catalog_hit_rate = sum(1 for r in results if r.catalog_hit) / n
    domain_hit_rate = sum(1 for r in results if r.domain_hit) / n
    kind_hit_rate = sum(1 for r in results if r.kind_hit) / n
    no_write_rate = sum(1 for r in results if r.no_write) / n
    passed = sum(1 for r in results if r.passed)
    pass_rate = passed / n
    targets = dict(gold.targets)
    targets_met = {
        "catalog_hit_rate_min": catalog_hit_rate >= float(targets.get("catalog_hit_rate_min", 0.0)),
        "domain_hit_rate_min": domain_hit_rate >= float(targets.get("domain_hit_rate_min", 0.0)),
        "no_write_rate_min": no_write_rate >= float(targets.get("no_write_rate_min", 1.0)),
        "pass_rate_min": pass_rate >= float(targets.get("pass_rate_min", 0.0)),
    }
    return Scoreboard(
        version=gold.version,
        segment_count=len(results),
        catalog_hit_rate=catalog_hit_rate,
        domain_hit_rate=domain_hit_rate,
        kind_hit_rate=kind_hit_rate,
        no_write_rate=no_write_rate,
        pass_rate=pass_rate,
        passed=passed,
        failed=len(results) - passed,
        targets=targets,
        targets_met=targets_met,
        segments=results,
    )
