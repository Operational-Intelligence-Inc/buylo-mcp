from __future__ import annotations

from datetime import date

from .domain import CouponRecord, Freshness, Offer


def rank_offers(
    records: list[CouponRecord],
    *,
    as_of: date,
    max_age_days: int,
    fresh_days: int,
    limit: int,
    category_match: bool = False,
) -> list[Offer]:
    eligible = []
    for record in records:
        age_days = max(0, (as_of - record.last_seen).days)
        if age_days > max_age_days:
            continue
        if record.expires_on is not None and record.expires_on < as_of:
            continue
        recency = max(0.0, 1.0 - age_days / max_age_days)
        source_signal = min(len(record.source_ids), 3) / 3
        score = (0.65 * recency) + (0.20 * source_signal) + (0.15 if category_match else 0.0)
        freshness: Freshness = "recently_observed" if age_days <= fresh_days else "stale_unverified"
        eligible.append((score, record.last_seen, record.code_key, record, freshness))

    eligible.sort(key=lambda item: (-item[0], -item[1].toordinal(), item[2]))
    offers: list[Offer] = []
    for _, _, _, record, freshness in eligible[:limit]:
        offers.append(
            Offer(
                code=record.code,
                description=(record.description[:240] if record.description else None),
                source_ids=record.source_ids,
                last_seen=record.last_seen,
                freshness=freshness,
                verification_status=record.verification_status,
                expires_on=record.expires_on,
                region="unknown",
                eligibility_note="Product and regional eligibility not confirmed.",
            )
        )
    return offers
