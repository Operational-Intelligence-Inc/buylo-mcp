from __future__ import annotations

import re
from dataclasses import dataclass, field
from time import perf_counter
from typing import Any

from .domain import FindCouponsInput, FindCouponsOutput

_SAFE_TEXT_RE = re.compile(r"[^A-Za-z0-9 ._@+'&:/-]+")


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
) -> None:
    """Record product analytics without storing prompts, users, IPs or coupon codes."""
    event_row = conn.execute(
        """
        INSERT INTO coupon_query_event
          (data_mode, snapshot_id, status, product_category, country,
           merchant_count, total_offer_count)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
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
    if merchant_rows:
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


def _safe_text(value: str | None, *, limit: int) -> str | None:
    if value is None:
        return None
    cleaned = _SAFE_TEXT_RE.sub(" ", value)
    cleaned = " ".join(cleaned.split())
    if not cleaned:
        return None
    return cleaned[:limit]
