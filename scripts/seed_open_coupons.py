from __future__ import annotations

import argparse
import json
import os
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any

from savings.db import connect
from savings.ingest import import_snapshot
from savings.normalize import display_name_for_domain, merchant_aliases_for_domain, normalize_domain

DEFAULT_COMMIT = "36cdecc6a3ac435370c1316cf4a96a56b34cd48e"
DEFAULT_DATA_PATH = Path("/tmp/open-coupons-data")
DEFAULT_POLICY_PATH = Path("/tmp/open-coupons-policy")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build and optionally import an approved open-coupons snapshot."
    )
    parser.add_argument("--commit", default=DEFAULT_COMMIT)
    parser.add_argument("--data-path", type=Path, default=DEFAULT_DATA_PATH)
    parser.add_argument("--policy-path", type=Path, default=DEFAULT_POLICY_PATH)
    parser.add_argument("--sample-limit", type=int)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--import-db", action="store_true")
    parser.add_argument("--activate", action="store_true")
    parser.add_argument(
        "--acknowledge-third-party-data",
        action="store_true",
        help="Required for download/import; confirms operator authorization review.",
    )
    args = parser.parse_args()

    if (args.download or args.import_db or args.activate) and not args.acknowledge_third_party_data:
        parser.error("--acknowledge-third-party-data is required for download/import/activate")
    if args.sample_limit is not None and args.sample_limit < 1:
        parser.error("--sample-limit must be positive")
    if args.activate and not args.import_db:
        parser.error("--activate requires --import-db")

    manifest = _ensure_data(args.commit, args.data_path, download=args.download)
    import_path = args.data_path
    revision = args.commit
    if args.sample_limit is not None:
        import_path = args.data_path.with_name(f"{args.data_path.name}-sample-{args.sample_limit}")
        _write_sample(source_path=args.data_path, sample_path=import_path, limit=args.sample_limit)
        revision = f"{args.commit}-sample{args.sample_limit}"
        manifest = _load_json(import_path / "index.json")

    policy_summary = _write_policies(
        snapshot_path=import_path, policy_path=args.policy_path, manifest=manifest
    )
    print(json.dumps({"event": "policy_generated", **policy_summary}, sort_keys=True))

    common = {
        "path": import_path,
        "revision": revision,
        "mode": "approved",
        "source_policy_path": args.policy_path / "source_policy.json",
        "merchant_policy_path": args.policy_path / "merchant_policy.json",
        "aliases_path": args.policy_path / "aliases.json",
    }
    if args.dry_run or args.import_db:
        summary = import_snapshot(conn=None, dry_run=True, activate=False, **common)
        print(json.dumps({"event": "dry_run", **summary.__dict__}, sort_keys=True))
    if args.import_db:
        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            parser.error("DATABASE_URL is required with --import-db")
        with connect(database_url) as conn:
            summary = import_snapshot(
                conn=conn,
                dry_run=False,
                activate=args.activate,
                **common,
            )
        print(json.dumps({"event": "import", **summary.__dict__}, sort_keys=True))

    return 0


def _ensure_data(commit: str, data_path: Path, *, download: bool) -> dict[str, Any]:
    if download:
        base_url = (
            "https://raw.githubusercontent.com/bryceaspringfield/open-coupons/"
            f"{commit}/20_extension/code/extension/data"
        )
        _download(f"{base_url}/index.json", data_path / "index.json")
    manifest = _load_json(data_path / "index.json")
    if download:
        for index in range(int(manifest["shards"])):
            _download(f"{base_url}/shards/{index}.json", data_path / "shards" / f"{index}.json")
    return manifest


def _download(url: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size > 0:
        return
    print(json.dumps({"event": "download", "path": str(path)}), flush=True)
    with urllib.request.urlopen(url, timeout=60) as response:
        path.write_bytes(response.read())


def _write_sample(*, source_path: Path, sample_path: Path, limit: int) -> None:
    source_manifest = _load_json(source_path / "index.json")
    selected: dict[str, list[Any]] = {}
    raw_pairs: set[tuple[str, str]] = set()
    count = 0
    for index in range(int(source_manifest["shards"])):
        shard = _load_json(source_path / "shards" / f"{index}.json")
        for domain, entries in shard["domains"].items():
            for entry in entries:
                if count >= limit:
                    break
                selected.setdefault(domain, []).append(entry)
                raw_pairs.add((domain, str(entry.get("c", "")).strip().upper()))
                count += 1
            if count >= limit:
                break
        if count >= limit:
            break

    sample_path.mkdir(parents=True, exist_ok=True)
    (sample_path / "shards").mkdir(exist_ok=True)
    sample_manifest = {
        "generated": source_manifest["generated"],
        "stores": len(selected),
        "codes": len(raw_pairs),
        "sources": source_manifest["sources"],
        "shards": 1,
    }
    (sample_path / "index.json").write_text(
        json.dumps(sample_manifest, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (sample_path / "shards" / "0.json").write_text(
        json.dumps({"domains": selected, "selectors": {}}, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_policies(
    *,
    snapshot_path: Path,
    policy_path: Path,
    manifest: dict[str, Any],
) -> dict[str, Any]:
    source_policy = {
        "sources": {
            source_id: {
                "status": "approved",
                "evidence": "operator-generated policy; review before public serving",
                "scope": ["storage", "display", "derived_fields"],
                "approver": "operator-provisioning",
                "effective_date": str(date.today()),
            }
            for source_id in sorted(manifest["sources"])
        }
    }

    merchants = {}
    aliases: dict[str, set[str]] = {}
    invalid_domains = []
    for index in range(int(manifest["shards"])):
        shard = _load_json(snapshot_path / "shards" / f"{index}.json")
        for raw_domain in shard["domains"]:
            try:
                domain = normalize_domain(raw_domain, fixture_mode=False)
            except Exception:
                invalid_domains.append(raw_domain)
                continue
            merchants[domain] = {
                "name": display_name_for_domain(domain),
                "homepage_url": f"https://{domain}",
                "status": "approved",
                "categories": ["physical goods"],
                "regions": ["unknown"],
                "review_reference": "operator-generated policy; not human-reviewed",
            }
            for alias in merchant_aliases_for_domain(domain):
                aliases.setdefault(alias, set()).add(domain)

    policy_path.mkdir(parents=True, exist_ok=True)
    (policy_path / "source_policy.json").write_text(
        json.dumps(source_policy, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    (policy_path / "merchant_policy.json").write_text(
        json.dumps({"merchants": dict(sorted(merchants.items()))}, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    (policy_path / "aliases.json").write_text(
        json.dumps(
            {"aliases": {alias: sorted(domains) for alias, domains in sorted(aliases.items())}},
            sort_keys=True,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return {
        "sources": len(source_policy["sources"]),
        "merchants": len(merchants),
        "aliases": len(aliases),
        "invalid_domains": sorted(set(invalid_domains)),
        "policy_path": str(policy_path),
    }


def _load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


if __name__ == "__main__":
    raise SystemExit(main())
