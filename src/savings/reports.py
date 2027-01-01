from __future__ import annotations

from datetime import date

from .domain import CouponRecord, ReportReason, ReportResultInput, ReportResultOutput
from .normalize import NormalizationError, normalize_code
from .policy import Policies
from .repository import Repository
from .resolver import resolve_merchant

_SUCCESS_NOTICE = "Thanks. Reports are aggregated by coupon and day and do not affect ranking yet."
_REFUSED_NOTICE = (
    "Report was not recorded. BuyLo only records checkout outcomes for known active codes."
)


def report_result(
    *,
    args: ReportResultInput,
    read_repo: Repository,
    write_repo: Repository,
    policies: Policies,
    data_mode: str,
    as_of: date,
    max_age_days: int,
) -> ReportResultOutput:
    snapshot = read_repo.active_snapshot(data_mode)
    if snapshot is None:
        return _refused("no_active_snapshot")

    resolved = resolve_merchant(
        repo=read_repo,
        policies=policies,
        requested=args.merchant,
        fixture_mode=data_mode == "fixture",
    )
    if resolved.resolution == "ambiguous":
        return _refused("ambiguous_merchant")
    if resolved.resolution == "out_of_scope":
        return _refused("merchant_policy")
    if resolved.resolution != "matched" or resolved.merchant_id is None:
        return _refused("merchant_not_found")

    try:
        _, code_key = normalize_code(args.code)
    except NormalizationError:
        return _refused("code_not_found")

    record = read_repo.coupon_for_code(snapshot.id, resolved.merchant_id, code_key)
    if (
        record is None
        or not policies.source_ids_allowed(record.source_ids)
        or not _is_currently_served(record=record, as_of=as_of, max_age_days=max_age_days)
    ):
        return _refused("code_not_found")

    write_repo.record_coupon_report(
        mode=data_mode,
        merchant_id=resolved.merchant_id,
        code_key=code_key,
        reported_on=as_of,
        worked=args.outcome == "worked",
    )
    return ReportResultOutput(recorded=True, reason=None, notice=_SUCCESS_NOTICE)


def report_backend_unavailable() -> ReportResultOutput:
    return ReportResultOutput(
        recorded=False,
        reason="backend_unavailable",
        notice="Report was not recorded because BuyLo could not reach its database.",
    )


def report_no_active_snapshot() -> ReportResultOutput:
    return _refused("no_active_snapshot")


def _refused(reason: ReportReason) -> ReportResultOutput:
    return ReportResultOutput(recorded=False, reason=reason, notice=_REFUSED_NOTICE)


def _is_currently_served(*, record: CouponRecord, as_of: date, max_age_days: int) -> bool:
    age_days = max(0, (as_of - record.last_seen).days)
    if age_days > max_age_days:
        return False
    return not (record.expires_on is not None and record.expires_on < as_of)
