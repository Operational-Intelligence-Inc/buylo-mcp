import os
from datetime import date
from pathlib import Path

import pytest

from savings.db import connect, migrate
from savings.domain import ReportResultInput
from savings.ingest import import_snapshot
from savings.policy import load_policies
from savings.reports import report_result
from savings.repository import PostgresRepository

pytestmark = pytest.mark.skipif(
    not os.getenv("DATABASE_URL"),
    reason="DATABASE_URL is required for Postgres integration tests",
)


def test_report_result_upserts_daily_counts() -> None:
    database_url = os.environ["DATABASE_URL"]
    migrate(database_url)
    with connect(database_url) as conn:
        import_snapshot(
            conn=conn,
            path=Path("fixtures/snapshot"),
            revision="fixture-v1",
            mode="fixture",
            source_policy_path=Path("fixtures/source_policy.json"),
            merchant_policy_path=Path("fixtures/merchant_policy.json"),
            aliases_path=Path("fixtures/aliases.json"),
            dry_run=False,
            activate=True,
        )
        repo = PostgresRepository(conn)
        policies = load_policies(
            source_policy_path=Path("fixtures/source_policy.json"),
            merchant_policy_path=Path("fixtures/merchant_policy.json"),
            aliases_path=Path("fixtures/aliases.json"),
            fixture_mode=True,
        )
        merchant = conn.execute(
            "SELECT id FROM merchant WHERE domain = %s",
            ("example-shoes.test",),
        ).fetchone()
        assert merchant is not None
        conn.execute(
            """
            DELETE FROM coupon_report_daily
             WHERE mode = 'fixture'
               AND merchant_id = %s
               AND code_key = 'DEMO20'
               AND reported_on = '2026-12-23'
            """,
            (merchant["id"],),
        )

        worked = report_result(
            args=ReportResultInput(
                merchant="Example Shoes",
                code="DEMO20",
                outcome="worked",
            ),
            read_repo=repo,
            write_repo=repo,
            policies=policies,
            data_mode="fixture",
            as_of=date(2026, 12, 23),
            max_age_days=90,
        )
        failed = report_result(
            args=ReportResultInput(
                merchant="Example Shoes",
                code="DEMO20",
                outcome="failed",
            ),
            read_repo=repo,
            write_repo=repo,
            policies=policies,
            data_mode="fixture",
            as_of=date(2026, 12, 23),
            max_age_days=90,
        )
        row = conn.execute(
            """
            SELECT worked_count, failed_count
              FROM coupon_report_daily
             WHERE mode = 'fixture'
               AND merchant_id = %s
               AND code_key = 'DEMO20'
               AND reported_on = '2026-12-23'
            """,
            (merchant["id"],),
        ).fetchone()

    assert worked.recorded is True
    assert failed.recorded is True
    assert row is not None
    assert row["worked_count"] == 1
    assert row["failed_count"] == 1
