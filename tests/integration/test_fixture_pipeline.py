import os
from pathlib import Path

import pytest

from savings.db import connect, migrate
from savings.ingest import import_snapshot
from savings.repository import PostgresRepository

pytestmark = pytest.mark.skipif(
    not os.getenv("DATABASE_URL"),
    reason="DATABASE_URL is required for Postgres integration tests",
)


def test_fixture_import_is_idempotent_and_activates() -> None:
    database_url = os.environ["DATABASE_URL"]
    migrate(database_url)
    with connect(database_url) as conn:
        dry = import_snapshot(
            conn=conn,
            path=Path("fixtures/snapshot"),
            revision="fixture-v1",
            mode="fixture",
            source_policy_path=Path("fixtures/source_policy.json"),
            merchant_policy_path=Path("fixtures/merchant_policy.json"),
            aliases_path=Path("fixtures/aliases.json"),
            dry_run=True,
            activate=False,
        )
        first = import_snapshot(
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
        second = import_snapshot(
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
        active = PostgresRepository(conn).active_snapshot("fixture")

    assert dry.eligible_codes == 3
    assert first.snapshot_id == second.snapshot_id
    assert active is not None
    assert active.imported_codes == 3
