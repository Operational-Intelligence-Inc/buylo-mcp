import os
from datetime import date

import pytest

from savings.db import connect, migrate
from savings.repository import PostgresRepository

pytestmark = pytest.mark.skipif(
    not os.getenv("DATABASE_URL"),
    reason="DATABASE_URL is required for Postgres integration tests",
)


def test_serving_role_counts_reports_per_day() -> None:
    database_url = os.environ["DATABASE_URL"]
    migrate(database_url)
    with connect(database_url) as conn:
        row = conn.execute(
            """
            INSERT INTO merchant (domain, display_name) VALUES ('report-test.test', 'Report Test')
            ON CONFLICT (domain) DO UPDATE SET display_name = EXCLUDED.display_name
            RETURNING id
            """
        ).fetchone()
        merchant_id = row["id"]
        conn.execute("DELETE FROM code_report_daily WHERE merchant_id = %s", (merchant_id,))

    with connect(os.getenv("SERVING_DATABASE_URL", database_url)) as conn:
        repo = PostgresRepository(conn)
        for worked in (True, True, False):
            repo.record_report(
                mode="fixture",
                merchant_id=merchant_id,
                code_key="DEMO20",
                reported_on=date(2026, 12, 28),
                worked=worked,
            )
        rows = conn.execute(
            "SELECT worked_count, failed_count FROM code_report_daily WHERE merchant_id = %s",
            (merchant_id,),
        ).fetchall()

    assert rows == [{"worked_count": 2, "failed_count": 1}]
