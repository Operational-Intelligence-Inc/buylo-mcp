from __future__ import annotations

from datetime import date

from .domain import ReportResultInput, ReportResultOutput
from .normalize import NormalizationError, normalize_code
from .policy import Policies
from .repository import Repository
from .resolver import resolve_merchant


def report_result(
    *,
    args: ReportResultInput,
    repo: Repository,
    policies: Policies,
    data_mode: str,
    as_of: date,
) -> ReportResultOutput:
    """Count one reported result, only for a code BuyLo can serve.

    Unknown stores and codes are refused, so callers cannot store free text.
    """
    snapshot = repo.active_snapshot(data_mode)
    if snapshot is None:
        return _refused("no_active_snapshot")
    resolved = resolve_merchant(
        repo=repo,
        policies=policies,
        requested=args.merchant,
        fixture_mode=data_mode == "fixture",
    )
    if resolved.resolution != "matched" or resolved.merchant_id is None:
        return _refused(resolved.reason or "merchant_not_found")
    try:
        _, code_key = normalize_code(args.code)
    except NormalizationError:
        return _refused("code_not_found")
    known = any(
        record.code_key == code_key and policies.source_ids_allowed(record.source_ids)
        for record in repo.coupons_for_merchant(snapshot.id, resolved.merchant_id)
    )
    if not known:
        return _refused("code_not_found")

    repo.record_report(
        mode=data_mode,
        merchant_id=resolved.merchant_id,
        code_key=code_key,
        reported_on=as_of,
        worked=args.worked,
    )
    return ReportResultOutput(recorded=True, reason=None)


def _refused(reason: str) -> ReportResultOutput:
    return ReportResultOutput(recorded=False, reason=reason)
