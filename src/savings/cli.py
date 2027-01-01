from __future__ import annotations

import argparse
import json
import sys

import uvicorn

from .config import ConfigError, Settings
from .db import connect, migrate
from .ingest import activate_snapshot, add_import_args, import_snapshot
from .repository import PostgresRepository
from .telemetry import analytics_summary
from .web import create_app


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="savings")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("migrate")
    add_import_args(sub.add_parser("import-snapshot"))
    status_parser = sub.add_parser("status")
    status_parser.add_argument("--mode", choices=["fixture", "approved"])
    activate_parser = sub.add_parser("activate")
    activate_parser.add_argument("--snapshot-id", type=int, required=True)
    activate_parser.add_argument("--mode", choices=["fixture", "approved"], required=True)
    rollback_parser = sub.add_parser("rollback")
    rollback_parser.add_argument("--snapshot-id", type=int, required=True)
    rollback_parser.add_argument("--mode", choices=["fixture", "approved"], required=True)
    analytics_parser = sub.add_parser("analytics")
    analytics_parser.add_argument("--days", type=int, default=7)
    analytics_parser.add_argument("--top-limit", type=int, default=20)
    sub.add_parser("serve")

    args = parser.parse_args(argv)
    try:
        settings = Settings.from_env()
        if args.command == "migrate":
            applied = migrate(settings.database_url)
            print(json.dumps({"applied": applied}))
            return 0
        if args.command == "import-snapshot":
            if args.dry_run:
                summary = import_snapshot(
                    conn=None,
                    path=args.path,
                    revision=args.revision,
                    mode=args.mode,
                    source_policy_path=settings.source_policy_path,
                    merchant_policy_path=settings.merchant_policy_path,
                    aliases_path=settings.aliases_path,
                    dry_run=args.dry_run,
                    activate=args.activate,
                )
            else:
                with connect(settings.database_url) as conn:
                    summary = import_snapshot(
                        conn=conn,
                        path=args.path,
                        revision=args.revision,
                        mode=args.mode,
                        source_policy_path=settings.source_policy_path,
                        merchant_policy_path=settings.merchant_policy_path,
                        aliases_path=settings.aliases_path,
                        dry_run=args.dry_run,
                        activate=args.activate,
                    )
            print(json.dumps(summary.__dict__, sort_keys=True))
            return 0
        if args.command == "status":
            mode = args.mode or settings.data_mode
            with connect(settings.database_url) as conn:
                snapshot = PostgresRepository(conn).active_snapshot(mode)
            print(snapshot.model_dump_json() if snapshot else json.dumps({"active": None}))
            return 0
        if args.command in {"activate", "rollback"}:
            with connect(settings.database_url) as conn, conn.transaction():
                activate_snapshot(conn, snapshot_id=args.snapshot_id, mode=args.mode)
            print(json.dumps({"activated": args.snapshot_id, "mode": args.mode}))
            return 0
        if args.command == "analytics":
            with connect(settings.analytics_database_url or settings.database_url) as conn:
                analytics_result = analytics_summary(
                    conn=conn,
                    days=args.days,
                    top_limit=args.top_limit,
                )
            print(json.dumps(analytics_result, sort_keys=True))
            return 0
        if args.command == "serve":
            uvicorn.run(
                create_app(settings),
                host=settings.mcp_host,
                port=settings.port,
                log_level=settings.log_level.lower(),
            )
            return 0
    except (ConfigError, Exception) as exc:  # noqa: BLE001
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
