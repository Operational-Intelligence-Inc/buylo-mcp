from __future__ import annotations

from datetime import date

from .domain import Alternative, FindCouponsInput, FindCouponsOutput, MerchantResult
from .policy import Policies
from .ranking import rank_offers
from .repository import Repository
from .resolver import resolve_merchant


def find_coupons(
    *,
    args: FindCouponsInput,
    repo: Repository,
    policies: Policies,
    data_mode: str,
    as_of: date,
    fresh_days: int,
    max_age_days: int,
    default_limit: int,
) -> FindCouponsOutput:
    snapshot = repo.active_snapshot(data_mode)
    notice = _notice(data_mode)
    if snapshot is None:
        return FindCouponsOutput(
            status="no_results",
            data_mode=data_mode,  # type: ignore[arg-type]
            dataset_generated_on=None,
            as_of=as_of,
            merchants=[],
            notice=notice,
        )

    limit = min(args.limit or default_limit, default_limit, 10)
    per_merchant_limit = min(3, limit)
    seen: set[str] = set()
    results: list[MerchantResult] = []

    for requested in args.merchants:
        if requested in seen:
            continue
        seen.add(requested)
        resolved = resolve_merchant(
            repo=repo,
            policies=policies,
            requested=requested,
            fixture_mode=data_mode == "fixture",
        )
        if (
            resolved.resolution != "matched"
            or resolved.domain is None
            or resolved.merchant_id is None
        ):
            alternatives = [
                Alternative(domain=domain, name=name) for domain, name in resolved.alternatives
            ]
            results.append(
                MerchantResult(
                    requested_merchant=_safe_requested(requested),
                    resolution=resolved.resolution,  # type: ignore[arg-type]
                    name=None,
                    domain=None,
                    homepage_url=None,
                    reason=resolved.reason,
                    alternatives=alternatives,
                    offers=[],
                )
            )
            continue

        if not policies.category_allowed(resolved.domain, args.product_category):
            results.append(
                MerchantResult(
                    requested_merchant=_safe_requested(requested),
                    resolution="out_of_scope",
                    name=resolved.name,
                    domain=resolved.domain,
                    homepage_url=None,
                    reason="category_policy",
                    alternatives=[],
                    offers=[],
                )
            )
            continue
        if not policies.country_allowed(resolved.domain, args.country):
            results.append(
                MerchantResult(
                    requested_merchant=_safe_requested(requested),
                    resolution="out_of_scope",
                    name=resolved.name,
                    domain=resolved.domain,
                    homepage_url=None,
                    reason="region_policy",
                    alternatives=[],
                    offers=[],
                )
            )
            continue

        records = repo.coupons_for_merchant(snapshot.id, resolved.merchant_id)
        records = [record for record in records if policies.source_ids_allowed(record.source_ids)]
        offers = rank_offers(
            records,
            as_of=as_of,
            max_age_days=max_age_days,
            fresh_days=fresh_days,
            limit=per_merchant_limit,
            category_match=bool(args.product_category),
        )
        policy = policies.merchants[resolved.domain]
        results.append(
            MerchantResult(
                requested_merchant=_safe_requested(requested),
                resolution="matched",
                name=resolved.name,
                domain=resolved.domain,
                homepage_url=policy.homepage_url if data_mode == "approved" else None,
                reason=None if offers else "no_eligible_coupons",
                alternatives=[],
                offers=offers,
            )
        )

    total_offers = sum(len(result.offers) for result in results)
    if not results or total_offers == 0:
        status = "no_results"
    elif any(result.resolution in {"ambiguous", "not_found", "out_of_scope"} for result in results):
        status = "partial"
    else:
        status = "ok"

    return FindCouponsOutput(
        status=status,  # type: ignore[arg-type]
        data_mode=data_mode,  # type: ignore[arg-type]
        dataset_generated_on=snapshot.generated_on,
        as_of=as_of,
        merchants=results,
        notice=notice,
    )


def _notice(mode: str) -> str:
    if mode == "fixture":
        return (
            "DEMO ONLY: fictional codes, not redeemable. "
            "Observed dates do not guarantee a coupon works."
        )
    return "Observed dates and source counts do not guarantee a coupon works or is eligible."


def _safe_requested(value: str) -> str:
    return " ".join(value.split())[:253]
