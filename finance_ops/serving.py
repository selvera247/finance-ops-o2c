"""L6 Cloud Run HTTP surface — health + free AR visibility + gated writes.

Free (no auth): health, status, aging, suggest, AR list/metrics/skus/queue.
Paid / ops writes: require FINANCE_OPS_API_TOKEN (Bearer or X-API-Token).

Run locally:
  uvicorn finance_ops.serving:app --host 0.0.0.0 --port 8080

Cloud Run sets PORT; see deploy/entrypoint.sh.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from finance_ops.lib.http_auth import (
    require_governance_token as _require_governance_token,
    require_write_token as _require_write_token,
    write_auth_status,
    write_token_expected as _write_token_expected,
)

app = FastAPI(
    title="finance_ops",
    version="0.8.0",
    description=(
        "Cash-Application Exception Copilot MVP (guidance-only apply) plus "
        "legacy AR queue / free wedges. Copilot routes under /v1/copilot/*."
    ),
)

_WEB_DIR = Path(__file__).resolve().parent / "web"
_LEAKAGE_PAGE = _WEB_DIR / "leakage.html"
_COPILOT_UI_DIR = _WEB_DIR / "copilot"
_COPILOT_PAGE = _COPILOT_UI_DIR / "index.html"
_COPILOT_EXAMPLES_PAGE = _COPILOT_UI_DIR / "examples.html"
# Legacy single-file shell kept for reference; workbench now uses component layer.
_COPILOT_LEGACY_PAGE = _WEB_DIR / "copilot.html"

from finance_ops.copilot.router import router as copilot_router  # noqa: E402

app.include_router(copilot_router)

if _COPILOT_UI_DIR.is_dir():
    app.mount(
        "/copilot-static",
        StaticFiles(directory=str(_COPILOT_UI_DIR)),
        name="copilot_static",
    )


def _html_page(path: Path, *, missing_detail: str) -> FileResponse:
    """Serve a static HTML page with no-cache headers."""
    if not path.is_file():
        raise HTTPException(status_code=404, detail=missing_detail)
    return FileResponse(
        path,
        media_type="text/html; charset=utf-8",
        headers={"Cache-Control": "no-cache"},
    )


class SearchBody(BaseModel):
    query: str = "collections escalation past due"
    top_k: int = 3


class AgingBody(BaseModel):
    customer_id: str = "CUST-ACME"


class ApprovalBody(BaseModel):
    kind: str = "write_off"
    amount: float = 125.0
    summary: str = "Cloud Run HITL smoke"
    related_ids: str = ""


class PaymentMatchBody(BaseModel):
    payment_id: str = "PAY-1001"
    invoice_id: str = ""


class DecideBody(BaseModel):
    approval_id: str
    decision: str = "approved"
    resume_token: str = ""
    actor: str = "api"


@app.get("/leakage")
def leakage_self_serve() -> FileResponse:
    """Browser self-serve: upload closed-won + invoices → gap report. No account."""
    return _html_page(_LEAKAGE_PAGE, missing_detail="leakage page missing")


@app.get("/copilot")
def copilot_workbench() -> FileResponse:
    """Copilot workbench — component-layer UI wired to /v1/copilot/*."""
    return _html_page(_COPILOT_PAGE, missing_detail="copilot page missing")


@app.get("/copilot/examples")
def copilot_ui_examples() -> FileResponse:
    """Story fixtures for Copilot UI components (empty / loading / error / ready)."""
    return _html_page(_COPILOT_EXAMPLES_PAGE, missing_detail="copilot examples page missing")


@app.get("/copilot/legacy")
def copilot_legacy_shell() -> FileResponse:
    """Previous single-file shell (reference only)."""
    return _html_page(_COPILOT_LEGACY_PAGE, missing_detail="legacy copilot page missing")


@app.get("/health")
def health() -> dict[str, Any]:
    from finance_ops.copilot.config import (
        copilot_email_evidence_enabled,
        copilot_mode,
        demo_apply_enabled,
        prototype_mode_label,
    )

    return {
        "status": "ok",
        "service": "finance_ops",
        "product_north_star": "cash_application_exception_copilot",
        "model": os.getenv("FINANCE_OPS_MODEL", "gemini-3.1-flash-lite"),
        "data_mode": os.getenv("FINANCE_OPS_DATA_MODE", "warehouse"),
        "auth": write_auth_status(),
        "self_serve": {
            "leakage": "/leakage",
            "copilot": "/copilot",
            "copilot_examples": "/copilot/examples",
        },
        "copilot": {
            "mode": copilot_mode(),
            "prototype_mode": prototype_mode_label(),
            "email_evidence": copilot_email_evidence_enabled(),
            "demo_apply": demo_apply_enabled(),
            "docs": "/docs",
            "ui_docs": "docs/copilot-ui.md",
            "queue": "/v1/copilot/queue",
            "examples": "/copilot/examples",
            "static": "/copilot-static/",
        },
    }


@app.get("/v1/status")
def platform_status() -> dict[str, Any]:
    from finance_ops.tools.bigquery_tools import bigquery_status
    from finance_ops.tools.graph_tools import graph_status
    from data_plane.vectors.embed import vertex_vector_status

    return {
        "status": "success",
        "warehouse": bigquery_status(),
        "vectors": vertex_vector_status(),
        "graph": graph_status(),
        "auth": write_auth_status(),
    }


@app.post("/v1/search_policies")
def api_search_policies(body: SearchBody) -> dict[str, Any]:
    from finance_ops.tools.rag_tools import search_policies

    return search_policies(body.query, top_k=body.top_k)


@app.post("/v1/aging")
def api_aging(body: AgingBody) -> dict[str, Any]:
    from finance_ops.tools.invoice_tools import aging_summary

    return aging_summary(body.customer_id)


@app.get("/v1/ar_exception_queue")
def api_ar_exception_queue(markdown: bool = False) -> dict[str, Any]:
    """Slice 1 — Spike A + B exception queue story + metrics (no dashboard)."""
    from finance_ops.tools.queue_tools import ar_exception_queue_summary

    return ar_exception_queue_summary(include_markdown=markdown)


class ArTriageBody(BaseModel):
    stage_sample: bool = True
    request_hitl: bool = False
    notify_slack: bool = False
    use_live_hubspot: bool = True


@app.post("/v1/ar_exception_triage")
@app.post("/v1/ar/triage")
def api_ar_exception_triage(
    body: ArTriageBody | None = None,
    authorization: str | None = Header(default=None),
    x_api_token: str | None = Header(default=None, alias="X-API-Token"),
) -> dict[str, Any]:
    """Slice 2 — ERP/HubSpot feed into durable triage (no auto-apply). Write-gated."""
    _require_write_token(authorization, x_api_token)
    from finance_ops.tools.queue_tools import start_ar_exception_triage

    body = body or ArTriageBody()
    return start_ar_exception_triage(
        stage_sample=body.stage_sample,
        request_hitl=body.request_hitl,
        notify_slack=body.notify_slack,
        use_live_hubspot=body.use_live_hubspot,
    )


@app.get("/v1/ar/exceptions")
def api_ar_list_exceptions(
    status: str = "open",
    lane: str | None = None,
    limit: int = 50,
) -> dict[str, Any]:
    """MVP product queue — list materialised ar_exceptions."""
    from finance_ops.services.queue_service import list_exceptions

    return list_exceptions(status=status or None, lane=lane, limit=limit)


@app.get("/v1/ar/exceptions/{exception_id}")
def api_ar_get_exception(exception_id: str) -> dict[str, Any]:
    from finance_ops.services.queue_service import get_exception

    out = get_exception(exception_id)
    if out.get("status") == "not_found":
        raise HTTPException(status_code=404, detail=out)
    return out


@app.post("/v1/ar/exceptions/sync")
def api_ar_sync_exceptions(
    authorization: str | None = Header(default=None),
    x_api_token: str | None = Header(default=None, alias="X-API-Token"),
) -> dict[str, Any]:
    """Materialise open exceptions from warehouse payments / portal / gaps. Write-gated."""
    _require_write_token(authorization, x_api_token)
    from finance_ops.services.queue_service import sync_from_warehouse

    return sync_from_warehouse()


@app.get("/v1/ar/metrics")
def api_ar_metrics() -> dict[str, Any]:
    """Cached product metrics (projection + legacy Spike A/B aggregates)."""
    from finance_ops.services.queue_service import queue_metrics

    return queue_metrics(use_cache=True)


@app.get("/v1/ar/skus")
def api_ar_skus() -> dict[str, Any]:
    from finance_ops.services.sku_catalog import list_skus

    return list_skus()


async def _run_free_csv_pair(
    file_a: UploadFile,
    file_b: UploadFile,
    *,
    runner: Any,
    arg_a: str,
    arg_b: str,
    company_name: str,
    top_n: int,
) -> dict[str, Any]:
    """Read two CSV uploads, run a free-wedge reporter, map errors to HTTP 400."""
    bytes_a = await file_a.read()
    bytes_b = await file_b.read()
    if not bytes_a or not bytes_b:
        raise HTTPException(status_code=400, detail="both CSV uploads are required")
    report = runner(
        **{
            arg_a: bytes_a,
            arg_b: bytes_b,
            "company_name": company_name.strip() or None,
            "top_n": top_n,
        }
    )
    if report.get("status") != "success":
        raise HTTPException(status_code=400, detail=report)
    return report


@app.post("/v1/ar/free_visibility")
async def api_ar_free_visibility(
    payments_csv: UploadFile = File(..., description="Unmatched payments CSV"),
    invoices_csv: UploadFile = File(..., description="Open AR / invoices CSV"),
    company_name: str = Form(default=""),
    top_n: int = Form(default=15),
) -> dict[str, Any]:
    """Free wedge — drop two CSVs, get suggestions + email markdown. No apply / no auth."""
    from finance_ops.runtime.free_csv_drop import run_free_csv_drop

    return await _run_free_csv_pair(
        payments_csv,
        invoices_csv,
        runner=run_free_csv_drop,
        arg_a="payments_csv",
        arg_b="invoices_csv",
        company_name=company_name,
        top_n=top_n,
    )


@app.post("/v1/ar/free_leakage")
async def api_ar_free_leakage(
    closed_won_csv: UploadFile = File(
        ..., description="CRM closed-won / sold-by-customer CSV"
    ),
    invoices_csv: UploadFile = File(..., description="Invoices / AR CSV"),
    company_name: str = Form(default=""),
    top_n: int = Form(default=25),
) -> dict[str, Any]:
    """Free wedge — sold vs invoiced leakage by customer. No apply / no auth."""
    from finance_ops.runtime.free_leakage_drop import run_free_leakage_drop

    return await _run_free_csv_pair(
        closed_won_csv,
        invoices_csv,
        runner=run_free_leakage_drop,
        arg_a="closed_won_csv",
        arg_b="invoices_csv",
        company_name=company_name,
        top_n=top_n,
    )


@app.post("/v1/request_approval")
def api_request_approval(
    body: ApprovalBody,
    authorization: str | None = Header(default=None),
    x_api_token: str | None = Header(default=None, alias="X-API-Token"),
) -> dict[str, Any]:
    _require_write_token(authorization, x_api_token)
    from finance_ops.tools.runtime_tools import request_approval

    return request_approval(
        kind=body.kind,
        amount=body.amount,
        summary=body.summary,
        related_ids=body.related_ids,
    )


@app.post("/v1/suggest_payment_match")
def api_suggest_payment_match(body: PaymentMatchBody) -> dict[str, Any]:
    """Free wedge — suggest only (no apply / no HITL)."""
    from finance_ops.tools.payment_tools import suggest_payment_match

    return suggest_payment_match(body.payment_id)


@app.post("/v1/request_cash_app_approval")
def api_request_cash_app_approval(
    body: PaymentMatchBody,
    authorization: str | None = Header(default=None),
    x_api_token: str | None = Header(default=None, alias="X-API-Token"),
) -> dict[str, Any]:
    """Paid path — opens HITL / may apply. Requires write token on Cloud Run."""
    _require_write_token(authorization, x_api_token)
    from finance_ops.tools.payment_tools import request_cash_app_approval

    return request_cash_app_approval(body.payment_id, invoice_id=body.invoice_id or "")


@app.post("/v1/decide_approval")
def api_decide_approval(
    body: DecideBody,
    authorization: str | None = Header(default=None),
    x_api_token: str | None = Header(default=None, alias="X-API-Token"),
) -> dict[str, Any]:
    _require_write_token(authorization, x_api_token)
    from finance_ops.tools.runtime_tools import decide_approval

    return decide_approval(
        body.approval_id,
        body.decision,
        resume_token=body.resume_token,
        actor=body.actor,
    )


@app.post("/v1/bootstrap")
def api_bootstrap(
    authorization: str | None = Header(default=None),
    x_api_token: str | None = Header(default=None, alias="X-API-Token"),
) -> dict[str, Any]:
    """Idempotent warehouse + vector + graph sync for cold Cloud Run instances."""
    _require_write_token(authorization, x_api_token)
    from data_plane.graph.sync import sync_knowledge_graph
    from data_plane.vectors.embed import build_policy_index
    from pipelines.batch.ingest import ingest_batch

    batch = ingest_batch(run_id="cloudrun-bootstrap")
    vectors = build_policy_index()
    graph = sync_knowledge_graph()
    return {"status": "success", "batch": batch, "vectors": vectors, "graph": graph}


@app.post("/v1/governance/sweep")
def api_governance_sweep(
    authorization: str | None = Header(default=None),
    x_governance_token: str | None = Header(default=None, alias="X-Governance-Token"),
) -> dict[str, Any]:
    """Cloud Scheduler target: TTL + eval lifecycle sweep (retire / deprecate / revoke).

    Auth required — not an agent tool. Send `Authorization: Bearer <token>` or
    `X-Governance-Token` matching FINANCE_OPS_GOVERNANCE_TOKEN.
    """
    _require_governance_token(authorization, x_governance_token)
    from finance_ops.governance.registry import sweep_lifecycle

    return sweep_lifecycle()


@app.get("/v1/governance/agents")
def api_governance_agents(
    authorization: str | None = Header(default=None),
    x_governance_token: str | None = Header(default=None, alias="X-Governance-Token"),
) -> dict[str, Any]:
    _require_governance_token(authorization, x_governance_token)
    from finance_ops.governance.registry import list_agents

    return {"status": "success", "agents": list_agents(), "needs_review": False}


@app.post("/v1/hubspot/webhook")
async def api_hubspot_webhook(
    request: Request,
    x_hubspot_signature_v3: str | None = Header(default=None, alias="X-HubSpot-Signature-v3"),
    x_hubspot_request_timestamp: str | None = Header(
        default=None, alias="X-HubSpot-Request-Timestamp"
    ),
) -> dict[str, Any]:
    """D7 — HubSpot webhook: v3 signature + 5-min replay window; durable DAG by deal id."""
    from finance_ops.governance.audit import append_audit
    from finance_ops.integrations.hubspot_webhook import (
        extract_deal_id,
        parse_webhook_body,
        start_deal_workflow,
        validate_signature_v3,
    )

    raw = await request.body()
    # Full target URL as configured in HubSpot (override via env for local/ngrok).
    public_base = os.getenv("HITL_PUBLIC_BASE_URL", "").rstrip("/")
    if public_base:
        full_uri = f"{public_base}/v1/hubspot/webhook"
    else:
        full_uri = str(request.url)

    ok, reason = validate_signature_v3(
        method="POST",
        full_uri=full_uri,
        body=raw,
        timestamp_ms=x_hubspot_request_timestamp or "",
        signature=x_hubspot_signature_v3 or "",
    )
    if not ok:
        append_audit(
            event="hubspot_webhook",
            agent="serving",
            decision="deny",
            tool="hubspot_webhook",
            reason=reason,
        )
        raise HTTPException(status_code=401, detail=f"invalid_hubspot_signature:{reason}")

    try:
        payload = parse_webhook_body(raw)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"invalid_json:{exc}") from exc

    deal_id = extract_deal_id(payload)
    if not deal_id:
        append_audit(
            event="hubspot_webhook",
            agent="serving",
            decision="ignore",
            tool="hubspot_webhook",
            reason="no_deal_id",
        )
        return {"status": "ignored", "reason": "no_deal_id", "needs_review": False}

    event = payload[0] if isinstance(payload, list) and payload else payload
    if not isinstance(event, dict):
        event = {"objectId": deal_id}
    result = start_deal_workflow(deal_id, event=event)
    append_audit(
        event="hubspot_webhook",
        agent="serving",
        decision="allow",
        tool="hubspot_webhook",
        args={"deal_id": deal_id},
        reason=result.get("workflow_status"),
        extra={"run_id": result.get("run_id")},
    )
    return result
