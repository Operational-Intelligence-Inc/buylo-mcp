from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import date
from typing import Any

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse, RedirectResponse
from starlette.routing import BaseRoute, Mount, Route

from .agent_setup import agent_setup_prompt
from .config import Settings
from .db import connect
from .domain import FindCouponsInput, ReportResultInput
from .mcp_server import build_mcp
from .policy import PolicyError, load_active_snapshot_policies, load_policies
from .reports import report_backend_unavailable, report_no_active_snapshot, report_result
from .repository import PostgresRepository
from .service import find_coupons
from .telemetry import Timer, analytics_summary, record_coupon_query, record_coupon_query_error

SUPPORT_URL = "https://www.getbuylo.com/contact"
PRIVACY_URL = "https://www.getbuylo.com/privacy"


def create_app(settings: Settings) -> Starlette:
    mcp = build_mcp(settings)
    mcp_app = mcp.streamable_http_app(
        streamable_http_path="/mcp",
        stateless_http=True,
        max_request_body_size=16 * 1024,
        host=settings.mcp_host,
    )

    @asynccontextmanager
    async def lifespan(app: Starlette) -> Any:
        del app
        async with mcp.session_manager.run():
            yield

    async def healthz(_: Any) -> PlainTextResponse:
        return PlainTextResponse("ok\n")

    async def readyz(_: Any) -> JSONResponse:
        try:
            with connect(settings.serving_database_url) as conn:
                repo = PostgresRepository(conn)
                snapshot = repo.active_snapshot(settings.data_mode)
            if snapshot is None:
                return JSONResponse(
                    {"ready": False, "reason": "no_active_snapshot"}, status_code=503
                )
            with connect(settings.serving_database_url) as conn:
                policies = _load_runtime_policies(settings, conn, snapshot.id)
            return JSONResponse(
                {
                    "ready": True,
                    "data_mode": settings.data_mode,
                    "snapshot_id": snapshot.id,
                    "dataset_generated_on": snapshot.generated_on.isoformat(),
                    "source_policy_sha256": policies.source_policy_sha256,
                    "merchant_policy_sha256": policies.merchant_policy_sha256,
                }
            )
        except Exception as exc:  # noqa: BLE001 - readiness must not leak internals.
            return JSONResponse({"ready": False, "reason": type(exc).__name__}, status_code=503)

    async def status(_: Any) -> JSONResponse:
        try:
            with connect(settings.serving_database_url) as conn:
                snapshot = PostgresRepository(conn).active_snapshot(settings.data_mode)
            if snapshot is None:
                return JSONResponse(
                    {
                        "active": None,
                        "data_mode": settings.data_mode,
                    },
                    status_code=503,
                )
            return JSONResponse(
                {
                    "active": {
                        "snapshot_id": snapshot.id,
                        "data_mode": snapshot.mode,
                        "dataset_generated_on": snapshot.generated_on.isoformat(),
                        "imported_stores": snapshot.imported_stores,
                        "imported_codes": snapshot.imported_codes,
                    }
                }
            )
        except Exception as exc:  # noqa: BLE001 - status must stay redacted.
            return JSONResponse({"active": None, "reason": type(exc).__name__}, status_code=503)

    async def privacy(_: Any) -> RedirectResponse:
        return RedirectResponse(PRIVACY_URL)

    async def support(_: Any) -> RedirectResponse:
        return RedirectResponse(SUPPORT_URL)

    async def ops_analytics(request: Request) -> JSONResponse:
        if settings.ops_token is None:
            return JSONResponse({"error": "not_found"}, status_code=404)
        if request.headers.get("authorization") != f"Bearer {settings.ops_token}":
            return JSONResponse({"error": "forbidden"}, status_code=403)
        try:
            days = int(request.query_params.get("days", "7"))
            top_limit = int(request.query_params.get("top_limit", "20"))
        except ValueError:
            return JSONResponse({"error": "invalid_query"}, status_code=400)
        try:
            with connect(settings.analytics_database_url or settings.database_url) as conn:
                return JSONResponse(analytics_summary(conn=conn, days=days, top_limit=top_limit))
        except Exception as exc:  # noqa: BLE001 - ops endpoint must stay redacted.
            return JSONResponse({"error": type(exc).__name__}, status_code=503)

    async def agent_setup(_: Any) -> PlainTextResponse:
        # text/plain, not text/markdown: some AI fetchers refuse markdown.
        headers = {"X-Content-Type-Options": "nosniff"}
        if settings.public_base_url is None:
            return PlainTextResponse(
                "Setup instructions are unavailable: PUBLIC_BASE_URL is not configured.\n",
                status_code=503,
                headers={**headers, "Cache-Control": "no-store"},
            )
        return PlainTextResponse(
            agent_setup_prompt(settings.public_base_url),
            headers={**headers, "Cache-Control": "public, max-age=300"},
        )

    routes: list[BaseRoute] = [
        Route("/healthz", healthz),
        Route("/readyz", readyz),
        Route("/status", status),
        Route("/privacy", privacy),
        Route("/support", support),
        Route("/ops/analytics", ops_analytics),
        Route("/agent-setup/prompt.md", agent_setup),
    ]
    routes.append(Mount("/", app=mcp_app))
    return Starlette(lifespan=lifespan, routes=routes)


def run_lookup(settings: Settings, payload: dict[str, Any]) -> dict[str, Any]:
    timer = Timer()
    snapshot_id: int | None = None
    try:
        args = FindCouponsInput.model_validate(payload)
        with connect(settings.serving_database_url) as conn:
            repo = PostgresRepository(conn)
            snapshot = repo.active_snapshot(settings.data_mode)
            if snapshot is None:
                raise PolicyError(f"no active {settings.data_mode} snapshot")
            snapshot_id = snapshot.id
            policies = _load_runtime_policies(settings, conn, snapshot.id)
            output = find_coupons(
                args=args,
                repo=repo,
                policies=policies,
                data_mode=settings.data_mode,
                as_of=date.today(),
                fresh_days=settings.fresh_days,
                max_age_days=settings.max_age_days,
                default_limit=settings.max_results,
            )
    except Exception as exc:
        _record_lookup_error(
            settings=settings,
            payload=payload,
            snapshot_id=snapshot_id,
            duration_ms=round(timer.ms()),
            error_type=type(exc).__name__,
        )
        raise
    _record_lookup_success(
        settings=settings,
        args=args,
        output=output,
        snapshot_id=snapshot_id,
        duration_ms=round(timer.ms()),
    )
    return output.model_dump(mode="json")


def run_report(settings: Settings, payload: dict[str, Any]) -> dict[str, Any]:
    args = ReportResultInput.model_validate(payload)
    try:
        with connect(settings.serving_database_url) as read_conn:
            read_repo = PostgresRepository(read_conn)
            snapshot = read_repo.active_snapshot(settings.data_mode)
            if snapshot is None:
                output = report_no_active_snapshot()
                return output.model_dump(mode="json")
            policies = _load_runtime_policies(settings, read_conn, snapshot.id)
            with connect(settings.analytics_database_url or settings.database_url) as write_conn:
                output = report_result(
                    args=args,
                    read_repo=read_repo,
                    write_repo=PostgresRepository(write_conn),
                    policies=policies,
                    data_mode=settings.data_mode,
                    as_of=date.today(),
                    max_age_days=settings.max_age_days,
                )
    except Exception:  # noqa: BLE001 - report_result returns a safe typed failure.
        output = report_backend_unavailable()
    return output.model_dump(mode="json")


def _record_lookup_success(
    *,
    settings: Settings,
    args: FindCouponsInput,
    output: Any,
    snapshot_id: int | None,
    duration_ms: int,
) -> None:
    if not settings.analytics_enabled or not settings.analytics_database_url:
        return
    try:
        with connect(settings.analytics_database_url) as conn:
            record_coupon_query(
                conn=conn,
                args=args,
                output=output,
                snapshot_id=snapshot_id,
                duration_ms=duration_ms,
            )
    except Exception:  # noqa: S110 - analytics must not break user requests.
        pass


def _record_lookup_error(
    *,
    settings: Settings,
    payload: dict[str, Any],
    snapshot_id: int | None,
    duration_ms: int,
    error_type: str,
) -> None:
    if not settings.analytics_enabled or not settings.analytics_database_url:
        return
    try:
        with connect(settings.analytics_database_url) as conn:
            record_coupon_query_error(
                conn=conn,
                payload=payload,
                data_mode=settings.data_mode,
                snapshot_id=snapshot_id,
                duration_ms=duration_ms,
                error_type=error_type,
            )
    except Exception:  # noqa: S110 - analytics must not break user requests.
        pass


def _load_runtime_policies(settings: Settings, conn: Any, snapshot_id: int) -> Any:
    if settings.data_mode == "approved" and settings.approved_policy_source == "active_snapshot":
        return load_active_snapshot_policies(conn=conn, snapshot_id=snapshot_id)
    return load_policies(
        source_policy_path=settings.source_policy_path,
        merchant_policy_path=settings.merchant_policy_path,
        aliases_path=settings.aliases_path,
        fixture_mode=settings.data_mode == "fixture",
    )
