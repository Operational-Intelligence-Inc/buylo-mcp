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


def test_dry_run_counts_raw_pairs_before_normalization_rejects(tmp_path: Path) -> None:
    snapshot = tmp_path / "snapshot"
    shards = snapshot / "shards"
    shards.mkdir(parents=True)
    (snapshot / "index.json").write_text(
        """
        {
          "generated": "2026-12-20",
          "stores": 2,
          "codes": 2,
          "shards": 1,
          "sources": ["demo_source"]
        }
        """,
        encoding="utf-8",
    )
    (shards / "0.json").write_text(
        """
        {
          "domains": {
            "valid-store.test": [
              {"c": "OK10", "d": "fixture", "s": ["demo_source"], "seen": "2026-12-20"}
            ],
            "bad_store.test": [
              {"c": "BAD10", "d": "fixture", "s": ["demo_source"], "seen": "2026-12-20"}
            ]
          },
          "selectors": {}
        }
        """,
        encoding="utf-8",
    )
    source_policy = tmp_path / "source_policy.json"
    source_policy.write_text(
        """
        {
          "sources": {
            "demo_source": {
              "status": "approved",
              "evidence": "test",
              "scope": ["storage", "display", "derived_fields"],
              "approver": "test",
              "effective_date": "2026-12-20"
            }
          }
        }
        """,
        encoding="utf-8",
    )
    merchant_policy = tmp_path / "merchant_policy.json"
    merchant_policy.write_text(
        """
        {
          "merchants": {
            "valid-store.test": {
              "name": "Valid Store",
              "homepage_url": null,
              "status": "approved",
              "categories": ["footwear"],
              "regions": ["unknown"],
              "review_reference": "test"
            }
          }
        }
        """,
        encoding="utf-8",
    )
    aliases = tmp_path / "aliases.json"
    aliases.write_text('{"aliases": {}}\n', encoding="utf-8")

    summary = import_snapshot(
        conn=None,
        path=snapshot,
        revision="test-invalid-domain",
        mode="fixture",
        source_policy_path=source_policy,
        merchant_policy_path=merchant_policy,
        aliases_path=aliases,
        dry_run=True,
        activate=False,
    )

    assert summary.raw_codes == 2
    assert summary.raw_stores == 2
    assert summary.eligible_codes == 1
    assert summary.rejected["NormalizationError"] == 1
