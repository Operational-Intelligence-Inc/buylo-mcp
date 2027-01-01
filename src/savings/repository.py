from __future__ import annotations

from datetime import date
from typing import Any, Protocol, cast

from psycopg import Connection

from .domain import CouponRecord, SnapshotInfo


class Repository(Protocol):
    def active_snapshot(self, mode: str) -> SnapshotInfo | None: ...
    def aliases_for(self, alias_normalized: str) -> list[tuple[str, str]]: ...
    def merchant_by_domain(self, domain: str) -> tuple[int, str] | None: ...
    def coupons_for_merchant(self, snapshot_id: int, merchant_id: int) -> list[CouponRecord]: ...
    def coupon_for_code(
        self, snapshot_id: int, merchant_id: int, code_key: str
    ) -> CouponRecord | None: ...
    def record_coupon_report(
        self,
        *,
        mode: str,
        merchant_id: int,
        code_key: str,
        reported_on: date,
        worked: bool,
    ) -> None: ...


class PostgresRepository:
    def __init__(self, conn: Connection[object]) -> None:
        self.conn = conn

    def active_snapshot(self, mode: str) -> SnapshotInfo | None:
        row = self.conn.execute(
            """
            SELECT s.id, s.mode, s.generated_on, s.imported_stores, s.imported_codes
              FROM active_dataset a
              JOIN dataset_snapshot s ON s.id = a.snapshot_id
             WHERE a.mode = %s AND s.status = 'ready'
            """,
            (mode,),
        ).fetchone()
        if not row:
            return None
        row_map = cast(dict[str, Any], row)
        return SnapshotInfo(
            id=int(row_map["id"]),
            mode=row_map["mode"],
            generated_on=row_map["generated_on"],
            imported_stores=int(row_map["imported_stores"]),
            imported_codes=int(row_map["imported_codes"]),
        )

    def aliases_for(self, alias_normalized: str) -> list[tuple[str, str]]:
        rows = self.conn.execute(
            """
            SELECT m.domain, m.display_name
              FROM merchant_alias a
              JOIN merchant m ON m.id = a.merchant_id
             WHERE a.alias_normalized = %s
             ORDER BY m.display_name, m.domain
            """,
            (alias_normalized,),
        ).fetchall()
        return [
            (cast(dict[str, Any], row)["domain"], cast(dict[str, Any], row)["display_name"])
            for row in rows
        ]

    def merchant_by_domain(self, domain: str) -> tuple[int, str] | None:
        row = self.conn.execute(
            "SELECT id, display_name FROM merchant WHERE domain = %s",
            (domain,),
        ).fetchone()
        if not row:
            return None
        row_map = cast(dict[str, Any], row)
        return int(row_map["id"]), row_map["display_name"]

    def coupons_for_merchant(self, snapshot_id: int, merchant_id: int) -> list[CouponRecord]:
        rows = self.conn.execute(
            """
            SELECT m.domain AS merchant_domain,
                   m.display_name AS merchant_name,
                   c.code, c.code_key, c.description, c.source_ids,
                   c.last_seen, c.expires_on, c.verification_status
              FROM coupon c
              JOIN merchant m ON m.id = c.merchant_id
             WHERE c.snapshot_id = %s AND c.merchant_id = %s
             ORDER BY c.last_seen DESC NULLS LAST, c.code_key ASC
            """,
            (snapshot_id, merchant_id),
        ).fetchall()
        return [
            CouponRecord(
                merchant_domain=cast(dict[str, Any], row)["merchant_domain"],
                merchant_name=cast(dict[str, Any], row)["merchant_name"],
                homepage_url=None,
                code=cast(dict[str, Any], row)["code"],
                code_key=cast(dict[str, Any], row)["code_key"],
                description=cast(dict[str, Any], row)["description"],
                source_ids=list(cast(dict[str, Any], row)["source_ids"]),
                last_seen=cast(dict[str, Any], row)["last_seen"],
                expires_on=cast(dict[str, Any], row)["expires_on"],
                verification_status=cast(dict[str, Any], row)["verification_status"],
            )
            for row in rows
        ]

    def coupon_for_code(
        self, snapshot_id: int, merchant_id: int, code_key: str
    ) -> CouponRecord | None:
        row = self.conn.execute(
            """
            SELECT m.domain AS merchant_domain,
                   m.display_name AS merchant_name,
                   c.code, c.code_key, c.description, c.source_ids,
                   c.last_seen, c.expires_on, c.verification_status
              FROM coupon c
              JOIN merchant m ON m.id = c.merchant_id
             WHERE c.snapshot_id = %s
               AND c.merchant_id = %s
               AND c.code_key = %s
             LIMIT 1
            """,
            (snapshot_id, merchant_id, code_key),
        ).fetchone()
        if not row:
            return None
        row_map = cast(dict[str, Any], row)
        return CouponRecord(
            merchant_domain=row_map["merchant_domain"],
            merchant_name=row_map["merchant_name"],
            homepage_url=None,
            code=row_map["code"],
            code_key=row_map["code_key"],
            description=row_map["description"],
            source_ids=list(row_map["source_ids"]),
            last_seen=row_map["last_seen"],
            expires_on=row_map["expires_on"],
            verification_status=row_map["verification_status"],
        )

    def record_coupon_report(
        self,
        *,
        mode: str,
        merchant_id: int,
        code_key: str,
        reported_on: date,
        worked: bool,
    ) -> None:
        self.conn.execute(
            """
            INSERT INTO coupon_report_daily AS r
              (mode, merchant_id, code_key, reported_on, worked_count, failed_count)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (mode, merchant_id, code_key, reported_on) DO UPDATE
              SET worked_count = r.worked_count + EXCLUDED.worked_count,
                  failed_count = r.failed_count + EXCLUDED.failed_count
            """,
            (mode, merchant_id, code_key, reported_on, int(worked), int(not worked)),
        )


class MemoryRepository:
    def __init__(
        self,
        *,
        snapshot: SnapshotInfo | None,
        merchants: dict[str, tuple[int, str]],
        aliases: dict[str, list[tuple[str, str]]],
        coupons: dict[int, list[CouponRecord]],
    ) -> None:
        self.snapshot = snapshot
        self.merchants = merchants
        self.aliases = aliases
        self.coupons = coupons
        self.reports: list[tuple[str, int, str, date, bool]] = []

    def active_snapshot(self, mode: str) -> SnapshotInfo | None:
        if self.snapshot and self.snapshot.mode == mode:
            return self.snapshot
        return None

    def aliases_for(self, alias_normalized: str) -> list[tuple[str, str]]:
        return self.aliases.get(alias_normalized, [])

    def merchant_by_domain(self, domain: str) -> tuple[int, str] | None:
        return self.merchants.get(domain)

    def coupons_for_merchant(self, snapshot_id: int, merchant_id: int) -> list[CouponRecord]:
        del snapshot_id
        return self.coupons.get(merchant_id, [])

    def coupon_for_code(
        self, snapshot_id: int, merchant_id: int, code_key: str
    ) -> CouponRecord | None:
        del snapshot_id
        return next(
            (record for record in self.coupons.get(merchant_id, []) if record.code_key == code_key),
            None,
        )

    def record_coupon_report(
        self,
        *,
        mode: str,
        merchant_id: int,
        code_key: str,
        reported_on: date,
        worked: bool,
    ) -> None:
        self.reports.append((mode, merchant_id, code_key, reported_on, worked))


def today_utc() -> date:
    return date.today()
