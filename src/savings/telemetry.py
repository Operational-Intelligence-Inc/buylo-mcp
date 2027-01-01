from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from time import perf_counter
from typing import Any, cast

from .domain import FindCouponsInput, FindCouponsOutput

_SAFE_TEXT_RE = re.compile(r"[^A-Za-z0-9 ._@+'&:/-]+")
_ERROR_STATUS = "error"


@dataclass
class Metrics:
    counters: dict[str, int] = field(default_factory=dict)

    def increment(self, name: str, *, status: str = "ok") -> None:
        key = f"{name}:{status}"
        self.counters[key] = self.counters.get(key, 0) + 1


class Timer:
    def __init__(self) -> None:
        self.started = perf_counter()

    def ms(self) -> float:
        return (perf_counter() - self.started) * 1000


metrics = Metrics()


def record_coupon_query(
    *,
    conn: Any,
    args: FindCouponsInput,
    output: FindCouponsOutput,
    snapshot_id: int | None,
    duration_ms: int | None = None,
) -> None:
    """Record product analytics without storing prompts, users, IPs or coupon codes."""
    event_row = conn.execute(
        """
        INSERT INTO coupon_query_event
          (data_mode, snapshot_id, status, product_category, country,
           merchant_count, total_offer_count, duration_ms)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id
        """,
        (
            output.data_mode,
            snapshot_id,
            output.status,
            _safe_text(args.product_category, limit=100),
            args.country,
            len(output.merchants),
            sum(len(merchant.offers) for merchant in output.merchants),
            duration_ms,
        ),
    ).fetchone()
    if not event_row:
        return
    event_id = int(event_row["id"])
    merchant_rows = [
        (
            event_id,
            index,
            _safe_text(merchant.requested_merchant, limit=253),
            merchant.resolution,
            _safe_text(merchant.domain, limit=253),
            _safe_text(merchant.name, limit=253),
            _safe_text(merchant.reason, limit=64),
            len(merchant.offers),
        )
        for index, merchant in enumerate(output.merchants)
    ]
    _insert_merchant_rows(conn, merchant_rows)


def record_coupon_query_error(
    *,
    conn: Any,
    payload: dict[str, Any],
    data_mode: str,
    snapshot_id: int | None,
    duration_ms: int,
    error_type: str,
) -> None:
    """Record a redacted failed tool invocation."""
    merchants = _payload_merchants(payload)
    event_row = conn.execute(
        """
        INSERT INTO coupon_query_event
          (data_mode, snapshot_id, status, product_category, country,
           merchant_count, total_offer_count, duration_ms, error_type)
        VALUES (%s, %s, %s, %s, %s, %s, 0, %s, %s)
        RETURNING id
        """,
        (
            data_mode,
            snapshot_id,
            _ERROR_STATUS,
            _safe_text(_payload_string(payload, "product_category"), limit=100),
            _safe_text(_payload_string(payload, "country"), limit=2),
            len(merchants),
            duration_ms,
            _safe_text(error_type, limit=128),
        ),
    ).fetchone()
    if not event_row:
        return
    event_id = int(event_row["id"])
    merchant_rows = [
        (
            event_id,
            index,
            _safe_text(merchant, limit=253),
            _ERROR_STATUS,
            None,
            None,
            _safe_text(error_type, limit=64),
            0,
        )
        for index, merchant in enumerate(merchants)
    ]
    _insert_merchant_rows(conn, merchant_rows)


def analytics_summary(*, conn: Any, days: int = 7, top_limit: int = 20) -> dict[str, Any]:
    bounded_days = max(1, min(days, 90))
    bounded_limit = max(1, min(top_limit, 100))
    daily_rows = conn.execute(
        """
        SELECT
          created_at::date AS day,
          count(*)::integer AS calls,
          count(*) FILTER (WHERE status = 'error')::integer AS errors,
          count(*) FILTER (WHERE total_offer_count = 0 AND status <> 'error')::integer
            AS empty_result_calls,
          coalesce(sum(total_offer_count), 0)::integer AS offers_returned,
          round(avg(duration_ms))::integer AS avg_duration_ms,
          percentile_cont(0.95) WITHIN GROUP (ORDER BY duration_ms)::integer
            AS p95_duration_ms
        FROM coupon_query_event
        WHERE created_at >= now() - (%s::integer * interval '1 day')
        GROUP BY created_at::date
        ORDER BY day DESC
        """,
        (bounded_days,),
    ).fetchall()
    no_code_rows = conn.execute(
        """
        SELECT
          lower(coalesce(m.requested_merchant, '')) AS requested_merchant_key,
          min(m.requested_merchant) AS requested_merchant,
          m.resolution,
          coalesce(m.reason, '') AS reason,
          count(*)::integer AS count
        FROM coupon_query_event e
        JOIN coupon_query_merchant m ON m.event_id = e.id
        WHERE e.created_at >= now() - (%s::integer * interval '1 day')
          AND e.status <> 'error'
          AND m.offer_count = 0
        GROUP BY lower(coalesce(m.requested_merchant, '')), m.resolution, m.reason
        ORDER BY count DESC, requested_merchant_key ASC
        LIMIT %s
        """,
        (bounded_days, bounded_limit),
    ).fetchall()
    return {
        "window_days": bounded_days,
        "daily": [_json_row(row) for row in daily_rows],
        "top_no_code_requests": [_json_row(row) for row in no_code_rows],
    }


def _insert_merchant_rows(conn: Any, merchant_rows: list[tuple[Any, ...]]) -> None:
    if not merchant_rows:
        return
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO coupon_query_merchant
              (event_id, position, requested_merchant, resolution, resolved_domain,
               resolved_name, reason, offer_count)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            merchant_rows,
        )


def _payload_string(payload: dict[str, Any], key: str) -> str | None:
    value = payload.get(key)
    return value if isinstance(value, str) else None


def _payload_merchants(payload: dict[str, Any]) -> list[str]:
    value = payload.get("merchants")
    if not isinstance(value, list):
        return []
    return [merchant for merchant in value[:5] if isinstance(merchant, str)]


def _json_row(row: Any) -> dict[str, Any]:
    result = dict(cast(dict[str, Any], row))
    for key, value in list(result.items()):
        if isinstance(value, date):
            result[key] = value.isoformat()
    return result


def _safe_text(value: str | None, *, limit: int) -> str | None:
    if value is None:
        return None
    cleaned = _SAFE_TEXT_RE.sub(" ", value)
    cleaned = " ".join(cleaned.split())
    if not cleaned:
        return None
    return cleaned[:limit]
