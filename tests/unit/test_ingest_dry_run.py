from pathlib import Path

from savings.ingest import import_snapshot


def test_fixture_dry_run_validates_without_database() -> None:
    summary = import_snapshot(
        conn=None,
        path=Path("fixtures/snapshot"),
        revision="fixture-v1",
        mode="fixture",
        source_policy_path=Path("fixtures/source_policy.json"),
        merchant_policy_path=Path("fixtures/merchant_policy.json"),
        aliases_path=Path("fixtures/aliases.json"),
        dry_run=True,
        activate=False,
    )

    assert summary.raw_codes == 5
    assert summary.eligible_codes == 3
    assert summary.snapshot_id is None
