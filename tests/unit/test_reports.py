from datetime import date
from pathlib import Path

import pytest

from savings.domain import CouponRecord, ReportResultInput, SnapshotInfo
from savings.policy import load_policies
from savings.reports import report_result
from savings.repository import MemoryRepository

TODAY = date(2026, 12, 28)


def _coupon(code: str, source: str) -> CouponRecord:
    return CouponRecord(
        merchant_domain="example-shoes.test",
        merchant_name="Example Shoes",
        homepage_url=None,
        code=code,
        code_key=code.upper(),
        description=None,
        source_ids=[source],
        last_seen=date(2026, 12, 20),
    )


def _repo() -> MemoryRepository:
    return MemoryRepository(
        snapshot=SnapshotInfo(
            id=1, mode="fixture", generated_on=TODAY, imported_stores=1, imported_codes=2
        ),
        merchants={"example-shoes.test": (1, "Example Shoes")},
        aliases={"example shoes": [("example-shoes.test", "Example Shoes")]},
        coupons={1: [_coupon("DEMO20", "demo_source"), _coupon("HIDDEN", "unknown_source")]},
    )


def _report(repo: MemoryRepository, merchant: str, code: str, worked: bool = True):
    return report_result(
        args=ReportResultInput(merchant=merchant, code=code, worked=worked),
        repo=repo,
        policies=load_policies(
            source_policy_path=Path("fixtures/source_policy.json"),
            merchant_policy_path=Path("fixtures/merchant_policy.json"),
            aliases_path=Path("fixtures/aliases.json"),
            fixture_mode=True,
        ),
        data_mode="fixture",
        as_of=TODAY,
    )


def test_records_known_code_by_name_or_domain() -> None:
    repo = _repo()
    assert _report(repo, "Example Shoes", " demo20 ").recorded
    assert _report(repo, "example-shoes.test", "DEMO20", worked=False).recorded
    assert repo.reports == [
        ("fixture", 1, "DEMO20", TODAY, True),
        ("fixture", 1, "DEMO20", TODAY, False),
    ]


@pytest.mark.parametrize(
    ("merchant", "code", "reason"),
    [
        ("Nike", "DEMO20", "merchant_not_found"),
        ("Example Shoes", "jane@example.com", "code_not_found"),
        ("Example Shoes", "https://evil.example", "code_not_found"),
        ("Example Shoes", "HIDDEN", "code_not_found"),
    ],
)
def test_refuses_anything_not_served(merchant: str, code: str, reason: str) -> None:
    repo = _repo()
    result = _report(repo, merchant, code)
    assert (result.recorded, result.reason) == (False, reason)
    assert repo.reports == []
