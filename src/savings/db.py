from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any, cast

import psycopg
from psycopg import Connection
from psycopg.rows import dict_row


class MigrationError(RuntimeError):
    pass


def connect(url: str, *, row_factory: Any = dict_row) -> Connection[object]:
    return psycopg.connect(url, row_factory=row_factory)


def migrate(database_url: str, migrations_dir: Path = Path("migrations")) -> list[str]:
    applied: list[str] = []
    with connect(database_url) as conn:
        conn.execute("SELECT pg_advisory_lock(725976421)")
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS schema_migration (
                    version text PRIMARY KEY,
                    checksum char(64) NOT NULL,
                    applied_at timestamptz NOT NULL DEFAULT now()
                )
                """
            )
            for path in sorted(migrations_dir.glob("*.sql")):
                version = path.name
                sql = path.read_text(encoding="utf-8")
                checksum = hashlib.sha256(sql.encode("utf-8")).hexdigest()
                existing = conn.execute(
                    "SELECT checksum FROM schema_migration WHERE version = %s",
                    (version,),
                ).fetchone()
                if existing:
                    existing_row = cast(dict[str, Any], existing)
                    if existing_row["checksum"] != checksum:
                        raise MigrationError(f"checksum changed for {version}")
                    continue
                with conn.transaction():
                    conn.execute(sql)
                    conn.execute(
                        "INSERT INTO schema_migration (version, checksum) VALUES (%s, %s)",
                        (version, checksum),
                    )
                applied.append(version)
        finally:
            conn.execute("SELECT pg_advisory_unlock(725976421)")
    return applied
