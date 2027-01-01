from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any, cast

from psycopg import Connection

from .domain import CouponRecord
from .normalize import (
    clean_description,
    merchant_aliases_for_domain,
    normalize_code,
    normalize_domain,
)
from .policy import Policies, load_policies, sha256_file


class IngestError(RuntimeError):
    pass


@dataclass(frozen=True)
class ImportSummary:
    dry_run: bool
    raw_stores: int
    raw_codes: int
    eligible_stores: int
    eligible_codes: int
    rejected: dict[str, int]
    snapshot_id: int | None
    activated: bool


def import_snapshot(
    *,
    conn: Connection[object] | None,
    path: Path,
    revision: str,
    mode: str,
    source_policy_path: Path,
    merchant_policy_path: Path,
    aliases_path: Path,
    dry_run: bool,
    activate: bool,
) -> ImportSummary:
    if mode not in {"fixture", "approved"}:
        raise IngestError("mode must be fixture or approved")
    fixture_mode = mode == "fixture"
    policies = load_policies(
        source_policy_path=source_policy_path,
        merchant_policy_path=merchant_policy_path,
        aliases_path=aliases_path,
        fixture_mode=fixture_mode,
    )
    manifest = _load_json(path / "index.json")
    generated_on = date.fromisoformat(str(manifest["generated"]))
    shard_count = int(manifest["shards"])
    reported_stores = int(manifest["stores"])
    reported_codes = int(manifest["codes"])
    declared_sources = set(str(item) for item in manifest.get("sources", []))
    if not declared_sources:
        raise IngestError("manifest must declare sources")

    shard_paths = [path / "shards" / f"{index}.json" for index in range(shard_count)]
    missing = [item for item in shard_paths if not item.is_file()]
    if missing:
        raise IngestError(f"missing shard(s): {', '.join(str(item) for item in missing)}")

    rejected: dict[str, int] = defaultdict(int)
    raw_pairs: set[tuple[str, str]] = set()
    grouped: dict[tuple[str, str], CouponRecord] = {}

    for shard_path in shard_paths:
        if shard_path.stat().st_size > 10 * 1024 * 1024:
            raise IngestError(f"shard too large: {shard_path}")
        shard = _load_json(shard_path)
        domains = shard.get("domains")
        if not isinstance(domains, dict):
            raise IngestError(f"{shard_path} missing domains")
        for raw_domain, entries in domains.items():
            if not isinstance(entries, list):
                raise IngestError(f"{raw_domain} entries must be list")
            for entry in entries:
                if isinstance(entry, dict):
                    raw_pairs.add((str(raw_domain), _raw_code_key(entry.get("c", ""))))
                try:
                    record = _record_from_entry(
                        raw_domain=raw_domain,
                        entry=entry,
                        policies=policies,
                        declared_sources=declared_sources,
                        fixture_mode=fixture_mode,
                    )
                except (IngestError, ValueError) as exc:
                    rejected[type(exc).__name__] += 1
                    continue

                key = (record.merchant_domain, record.code_key)
                if not policies.merchant_allowed(record.merchant_domain):
                    rejected["merchant_policy"] += 1
                    continue
                if not policies.source_ids_allowed(record.source_ids):
                    rejected["source_policy"] += 1
                    continue
                grouped[key] = _merge(grouped.get(key), record)

    if (
        len({domain for domain, _ in raw_pairs}) != reported_stores
        or len(raw_pairs) != reported_codes
    ):
        raise IngestError("manifest counts do not match raw distinct records")
    if mode == "approved" and not grouped:
        raise IngestError("approved mode cannot activate an empty catalog")

    content_sha = _content_sha(path, shard_paths)
    manifest_sha = sha256_file(path / "index.json")

    if dry_run:
        return ImportSummary(
            dry_run=True,
            raw_stores=reported_stores,
            raw_codes=reported_codes,
            eligible_stores=len({domain for domain, _ in grouped}),
            eligible_codes=len(grouped),
            rejected=dict(rejected),
            snapshot_id=None,
            activated=False,
        )

    if conn is None:
        raise IngestError("database connection required unless --dry-run is set")

    with conn.transaction():
        conn.execute("SELECT pg_advisory_xact_lock(725976422)")
        existing = conn.execute(
            """
            SELECT id FROM dataset_snapshot
            WHERE mode = %s AND origin = %s AND revision = %s AND content_sha256 = %s
              AND source_policy_sha256 = %s AND merchant_policy_sha256 = %s
              AND status = 'ready'
            """,
            (
                mode,
                "open-coupons-format",
                revision,
                content_sha,
                policies.source_policy_sha256,
                policies.merchant_policy_sha256,
            ),
        ).fetchone()
        if existing:
            snapshot_id = int(cast(dict[str, Any], existing)["id"])
        else:
            snapshot_id = _create_snapshot(
                conn=conn,
                mode=mode,
                revision=revision,
                generated_on=generated_on,
                manifest_sha=manifest_sha,
                content_sha=content_sha,
                policies=policies,
                reported_stores=reported_stores,
                reported_codes=reported_codes,
            )
            _load_records(conn, snapshot_id, grouped.values(), policies)
            conn.execute(
                """
                UPDATE dataset_snapshot
                   SET status = 'ready',
                       completed_at = now(),
                       imported_stores = %s,
                       imported_codes = %s
                 WHERE id = %s
                """,
                (len({domain for domain, _ in grouped}), len(grouped), snapshot_id),
            )
        if activate:
            activate_snapshot(conn, snapshot_id=snapshot_id, mode=mode)

    return ImportSummary(
        dry_run=False,
        raw_stores=reported_stores,
        raw_codes=reported_codes,
        eligible_stores=len({domain for domain, _ in grouped}),
        eligible_codes=len(grouped),
        rejected=dict(rejected),
        snapshot_id=snapshot_id,
        activated=activate,
    )


def activate_snapshot(conn: Connection[object], *, snapshot_id: int, mode: str) -> None:
    row = conn.execute(
        """
        SELECT id FROM dataset_snapshot
        WHERE id = %s AND mode = %s AND status = 'ready'
          AND completed_at IS NOT NULL
          AND imported_codes IS NOT NULL
        """,
        (snapshot_id, mode),
    ).fetchone()
    if not row:
        raise IngestError("snapshot is not ready for activation")
    conn.execute(
        """
        INSERT INTO active_dataset (mode, snapshot_id)
        VALUES (%s, %s)
        ON CONFLICT (mode)
        DO UPDATE SET snapshot_id = EXCLUDED.snapshot_id, activated_at = now()
        """,
        (mode, snapshot_id),
    )


def _record_from_entry(
    *,
    raw_domain: str,
    entry: Any,
    policies: Policies,
    declared_sources: set[str],
    fixture_mode: bool,
) -> CouponRecord:
    if not isinstance(entry, dict):
        raise IngestError("entry must be object")
    domain = normalize_domain(raw_domain, fixture_mode=fixture_mode)
    code, code_key = normalize_code(str(entry.get("c", "")))
    source_ids = sorted(set(str(item) for item in entry.get("s", [])))
    if not source_ids or not set(source_ids).issubset(declared_sources):
        raise IngestError("unknown or missing source")
    seen_raw = entry.get("seen")
    if not seen_raw:
        raise IngestError("seen date required")
    seen = date.fromisoformat(str(seen_raw))
    if seen > date.today():
        raise IngestError("future seen date")
    merchant = policies.merchants.get(domain)
    merchant_name = merchant.name if merchant else domain
    homepage_url = merchant.homepage_url if merchant else None
    return CouponRecord(
        merchant_domain=domain,
        merchant_name=merchant_name,
        homepage_url=homepage_url,
        code=code,
        code_key=code_key,
        description=clean_description(entry.get("d")),
        source_ids=source_ids,
        last_seen=seen,
    )


def _merge(existing: CouponRecord | None, new: CouponRecord) -> CouponRecord:
    if existing is None:
        return new
    source_ids = sorted(set(existing.source_ids) | set(new.source_ids))
    if new.last_seen > existing.last_seen:
        chosen = new
    elif new.last_seen < existing.last_seen:
        chosen = existing
    else:
        chosen = min(existing, new, key=lambda item: (item.description or "", item.code))
    return chosen.model_copy(update={"source_ids": source_ids})


def _raw_code_key(value: Any) -> str:
    return str(value).strip().upper()


def _create_snapshot(
    *,
    conn: Connection[object],
    mode: str,
    revision: str,
    generated_on: date,
    manifest_sha: str,
    content_sha: str,
    policies: Policies,
    reported_stores: int,
    reported_codes: int,
) -> int:
    row = conn.execute(
        """
        INSERT INTO dataset_snapshot
          (mode, origin, revision, generated_on, manifest_sha256, content_sha256,
           source_policy_sha256, merchant_policy_sha256, status,
           reported_stores, reported_codes)
        VALUES (%s, 'open-coupons-format', %s, %s, %s, %s, %s, %s,
                'staging', %s, %s)
        RETURNING id
        """,
        (
            mode,
            revision,
            generated_on,
            manifest_sha,
            content_sha,
            policies.source_policy_sha256,
            policies.merchant_policy_sha256,
            reported_stores,
            reported_codes,
        ),
    ).fetchone()
    return int(cast(dict[str, Any], row)["id"])


def _load_records(
    conn: Connection[object],
    snapshot_id: int,
    records: Any,
    policies: Policies,
) -> None:
    record_list = sorted(records, key=lambda item: (item.merchant_domain, item.code_key))
    domains = sorted({record.merchant_domain for record in record_list})
    if not domains:
        return

    merchant_names: dict[str, str] = {}
    for record in record_list:
        merchant_names.setdefault(record.merchant_domain, record.merchant_name)
    merchant_rows = [
        (
            domain,
            merchant_names[domain],
        )
        for domain in domains
    ]
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO merchant (domain, display_name)
            VALUES (%s, %s)
            ON CONFLICT (domain) DO UPDATE SET display_name = EXCLUDED.display_name
            """,
            merchant_rows,
        )
    merchant_id_rows = conn.execute(
        "SELECT id, domain FROM merchant WHERE domain = ANY(%s)",
        (domains,),
    ).fetchall()
    merchant_ids = {
        cast(dict[str, Any], row)["domain"]: int(cast(dict[str, Any], row)["id"])
        for row in merchant_id_rows
    }

    alias_rows = [
        (alias, merchant_ids[domain])
        for domain in domains
        for alias in merchant_aliases_for_domain(domain)
        if domain in merchant_ids
    ]
    alias_rows.extend(
        (alias, merchant_ids[domain])
        for alias, alias_domains in policies.aliases.items()
        for domain in alias_domains
        if domain in merchant_ids
    )
    if alias_rows:
        with conn.cursor() as cur:
            cur.executemany(
                """
                INSERT INTO merchant_alias (alias_normalized, merchant_id)
                VALUES (%s, %s)
                ON CONFLICT DO NOTHING
                """,
                alias_rows,
            )

    coupon_rows = [
        (
            snapshot_id,
            merchant_ids[record.merchant_domain],
            record.code,
            record.code_key,
            record.description,
            record.source_ids,
            record.last_seen,
            record.expires_on,
            record.verification_status,
        )
        for record in record_list
    ]
    with conn.cursor() as cur:
        cur.executemany(
            """
            INSERT INTO coupon
              (snapshot_id, merchant_id, code, code_key, description, source_ids,
               last_seen, expires_on, verification_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (snapshot_id, merchant_id, code_key) DO NOTHING
            """,
            coupon_rows,
        )


def _content_sha(root: Path, shard_paths: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in [root / "index.json", *shard_paths]:
        rel = path.relative_to(root).as_posix()
        digest.update(rel.encode())
        digest.update(b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).hexdigest().encode())
        digest.update(b"\0")
    return digest.hexdigest()


def _load_json(path: Path) -> Any:
    def no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise IngestError(f"duplicate JSON key {key}")
            result[key] = value
        return result

    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle, object_pairs_hook=no_duplicates)


def add_import_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--path", type=Path, required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--mode", choices=["fixture", "approved"], required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--activate", action="store_true")
