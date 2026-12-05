"""Finance AI Deployment Manager — kit registry + engagement RBAC."""

from __future__ import annotations

from pathlib import Path

import yaml

from finance_ops.governance.rbac import is_tool_allowed
from finance_ops.practice.kits import get_kit, list_engagement_spine, list_kits, load_kit_registry
from finance_ops.tools import practice_tools


def test_kit_registry_loads_all_domains() -> None:
    reg = load_kit_registry()
    assert reg["product"] == "finance-ai-deployment-manager"
    kits = reg["kits"]
    assert len(kits) >= 28
    domains = {k["domain"] for k in kits}
    assert domains == {"meta", "o2c", "close", "p2p", "platform"}
    statuses = {k["status"] for k in kits}
    assert "Ready" in statuses
    assert "Stub" in statuses


def test_list_kits_filters() -> None:
    o2c = list_kits(domain="o2c")
    assert o2c
    assert all(k["domain"] == "o2c" for k in o2c)
    ready = list_kits(status="Ready")
    assert any(k["slug"] == "cash-app-exceptions" for k in ready)
    assert all(k["status"] == "Ready" for k in ready)


def test_get_kit_flagship() -> None:
    kit = get_kit("cash-app-exceptions")
    assert kit["status"] == "Ready"
    assert kit["domain"] == "o2c"
    assert "ocfo-kit-cash-app-exceptions.md" in kit["doc"]


def test_engagement_spine_order() -> None:
    spine = list_engagement_spine()
    slugs = [k["slug"] for k in spine]
    assert slugs[0] == "discovery-output"
    assert "handoff-package" in slugs
    assert "value-capture" in slugs
    assert "kit-registry" in slugs


def test_practice_tools_return_evidence(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("FINANCE_OPS_EVIDENCE_DIR", str(tmp_path / "evidence"))
    # evidence dir may be path-module based; still assert tool shape
    listed = practice_tools.list_kits(domain="meta")
    assert listed["status"] == "ok"
    assert listed["count"] >= 1
    assert "evidence_id" in listed

    got = practice_tools.get_kit("cash-app-exceptions")
    assert got["status"] == "ok"
    assert got["kit"]["slug"] == "cash-app-exceptions"

    spine = practice_tools.list_engagement_spine()
    assert spine["status"] == "ok"
    assert spine["count"] >= 4

    missing = practice_tools.get_kit("not-a-real-kit")
    assert missing["status"] == "error"


def test_kit_docs_exist_for_registry_entries() -> None:
    root = Path(__file__).resolve().parents[1]
    reg = load_kit_registry()
    for kit in reg["kits"]:
        doc = root / kit["doc"]
        assert doc.is_file(), f"missing doc for {kit['slug']}: {doc}"


def test_yaml_matches_markdown_registry_counts() -> None:
    root = Path(__file__).resolve().parents[1]
    yaml_count = len(load_kit_registry()["kits"])
    md = (root / "docs/ocfo-practice/kit-registry.md").read_text(encoding="utf-8")
    assert f"**Count:** {yaml_count} kits" in md


def test_engagement_agents_rbac() -> None:
    for agent in ("discovery_agent", "controls_agent", "handoff_agent", "value_agent"):
        ok, reason = is_tool_allowed(agent, "list_kits")
        assert ok, reason
        ok, reason = is_tool_allowed(agent, "get_kit")
        assert ok, reason
        denied, why = is_tool_allowed(agent, "apply_payment_match")
        assert denied is False
        assert why in {
            "tool_not_in_allowlist",
            "engagement_denied_payment_or_approval_mutating",
        }

    ok, _ = is_tool_allowed("controls_agent", "list_pending_approvals")
    assert ok
    ok, _ = is_tool_allowed("finance_ops_coordinator", "list_kits")
    assert ok


def test_registry_yaml_includes_engagement_agents() -> None:
    root = Path(__file__).resolve().parents[1]
    data = yaml.safe_load(
        (root / "finance_ops/governance/registry.yaml").read_text(encoding="utf-8")
    )
    names = {a["name"] for a in data["agents"]}
    for name in (
        "discovery_agent",
        "controls_agent",
        "handoff_agent",
        "value_agent",
        "finance_ops_coordinator",
    ):
        assert name in names


def test_engagement_agents_importable() -> None:
    from finance_ops.specialists import (
        controls_agent,
        discovery_agent,
        handoff_agent,
        value_agent,
    )

    assert discovery_agent.name == "discovery_agent"
    assert controls_agent.name == "controls_agent"
    assert handoff_agent.name == "handoff_agent"
    assert value_agent.name == "value_agent"

    from finance_ops.agent import root_agent

    sub_names = [a.name for a in root_agent.sub_agents]
    for name in (
        "discovery_agent",
        "controls_agent",
        "handoff_agent",
        "value_agent",
        "invoice_agent",
        "payments_agent",
    ):
        assert name in sub_names
