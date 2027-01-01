import json
from pathlib import Path

from scripts.seed_open_coupons import _write_policies


def test_seed_policy_generation_writes_domain_aliases_and_curated_names(tmp_path: Path) -> None:
    snapshot = tmp_path / "snapshot"
    shards = snapshot / "shards"
    policy_path = tmp_path / "policy"
    shards.mkdir(parents=True)
    (shards / "0.json").write_text(
        json.dumps(
            {
                "domains": {
                    "nike.com": [],
                    "target.com": [],
                    "bestbuy.com": [],
                },
                "selectors": {},
            }
        ),
        encoding="utf-8",
    )
    manifest = {
        "generated": "2026-12-30",
        "stores": 3,
        "codes": 0,
        "sources": ["couponfollow"],
        "shards": 1,
    }

    summary = _write_policies(snapshot_path=snapshot, policy_path=policy_path, manifest=manifest)

    merchants = json.loads((policy_path / "merchant_policy.json").read_text())["merchants"]
    aliases = json.loads((policy_path / "aliases.json").read_text())["aliases"]
    assert summary["aliases"] >= 4
    assert merchants["nike.com"]["name"] == "Nike"
    assert merchants["target.com"]["name"] == "Target"
    assert merchants["bestbuy.com"]["name"] == "Best Buy"
    assert aliases["nike"] == ["nike.com"]
    assert aliases["target"] == ["target.com"]
    assert aliases["best buy"] == ["bestbuy.com"]
    assert aliases["bestbuy"] == ["bestbuy.com"]
