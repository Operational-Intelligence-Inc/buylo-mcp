from datetime import date
from pathlib import Path

from savings.domain import CouponRecord, ReportResultInput, SnapshotInfo
from savings.policy import load_policies
from savings.reports import report_result
from savings.repository import MemoryRepository


def _repo() -> MemoryRepository:
    return MemoryRepository(
        snapshot=SnapshotInfo(
            id=1,
            mode="fixture",
            generated_on=date(2026, 12, 20),
            imported_stores=2,
            imported_codes=3,
        ),
        merchants={
            "example-shoes.test": (1, "Example Shoes"),
            "example-outdoor.test": (2, "Example Outdoor"),
        },
        aliases={
            "example shoes": [("example-shoes.test", "Example Shoes")],
            "example": [
                ("example-outdoor.test", "Example Outdoor"),
                ("example-shoes.test", "Example Shoes"),
            ],
        },
        coupons={
            1: [
                CouponRecord(
                    merchant_domain="example-shoes.test",
                    merchant_name="Example Shoes",
                    homepage_url=None,
                    code="DEMO20",
                    code_key="DEMO20",
                    description="20% off selected shoes (fictional)",
                    source_ids=["demo_source"],
                    last_seen=date(2026, 12, 20),
                ),
                CouponRecord(
                    merchant_domain="example-shoes.test",
                    merchant_name="Example Shoes",
                    homepage_url=None,
                    code="PRIVATE",
                    code_key="PRIVATE",
                    description="Internal-only fixture",
                    source_ids=["demo_internal_only"],
                    last_seen=date(2026, 12, 20),
                ),
                CouponRecord(
                    merchant_domain="example-shoes.test",
                    merchant_name="Example Shoes",
                    homepage_url=None,
                    code="OLD5",
                    code_key="OLD5",
                    description="Stale fixture",
                    source_ids=["demo_source"],
                    last_seen=date(2026, 1, 1),
                ),
            ],
            2: [],
        },
    )


def _policies():
    return load_policies(
        source_policy_path=Path("fixtures/source_policy.json"),
        merchant_policy_path=Path("fixtures/merchant_policy.json"),
        aliases_path=Path("fixtures/aliases.json"),
        fixture_mode=True,
    )


def test_report_result_records_known_code_once_per_call() -> None:
    repo = _repo()

    result = report_result(
        args=ReportResultInput(
            merchant="Example Shoes",
            code=" demo20 ",
            outcome="worked",
        ),
        read_repo=repo,
        write_repo=repo,
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        max_age_days=90,
    )

    assert result.recorded is True
    assert result.reason is None
    assert "do not affect ranking yet" in result.notice
    assert repo.reports == [("fixture", 1, "DEMO20", date(2026, 12, 23), True)]


def test_report_result_records_failed_outcome() -> None:
    repo = _repo()

    result = report_result(
        args=ReportResultInput(
            merchant="example-shoes.test",
            code="DEMO20",
            outcome="failed",
        ),
        read_repo=repo,
        write_repo=repo,
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        max_age_days=90,
    )

    assert result.recorded is True
    assert repo.reports == [("fixture", 1, "DEMO20", date(2026, 12, 23), False)]


def test_report_result_refuses_unknown_code_without_storing_text() -> None:
    repo = _repo()

    result = report_result(
        args=ReportResultInput(
            merchant="Example Shoes",
            code="NOT_REAL",
            outcome="failed",
        ),
        read_repo=repo,
        write_repo=repo,
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        max_age_days=90,
    )

    assert result.recorded is False
    assert result.reason == "code_not_found"
    assert repo.reports == []


def test_report_result_refuses_ambiguous_merchant() -> None:
    repo = _repo()

    result = report_result(
        args=ReportResultInput(
            merchant="Example",
            code="DEMO20",
            outcome="worked",
        ),
        read_repo=repo,
        write_repo=repo,
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        max_age_days=90,
    )

    assert result.recorded is False
    assert result.reason == "ambiguous_merchant"
    assert repo.reports == []


def test_report_result_refuses_internal_only_source() -> None:
    repo = _repo()

    result = report_result(
        args=ReportResultInput(
            merchant="Example Shoes",
            code="PRIVATE",
            outcome="worked",
        ),
        read_repo=repo,
        write_repo=repo,
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        max_age_days=90,
    )

    assert result.recorded is False
    assert result.reason == "code_not_found"
    assert repo.reports == []


def test_report_result_refuses_stale_code_that_would_not_be_served() -> None:
    repo = _repo()

    result = report_result(
        args=ReportResultInput(
            merchant="Example Shoes",
            code="OLD5",
            outcome="worked",
        ),
        read_repo=repo,
        write_repo=repo,
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        max_age_days=90,
    )

    assert result.recorded is False
    assert result.reason == "code_not_found"
    assert repo.reports == []


def test_report_result_refuses_when_no_active_snapshot() -> None:
    repo = _repo()
    repo.snapshot = None

    result = report_result(
        args=ReportResultInput(
            merchant="Example Shoes",
            code="DEMO20",
            outcome="worked",
        ),
        read_repo=repo,
        write_repo=repo,
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        max_age_days=90,
    )

    assert result.recorded is False
    assert result.reason == "no_active_snapshot"
    assert repo.reports == []
