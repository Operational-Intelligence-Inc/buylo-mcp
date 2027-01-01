from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Settings:
    database_url: str
    serving_database_url: str
    data_mode: str = "fixture"
    source_policy_path: Path = Path("fixtures/source_policy.json")
    merchant_policy_path: Path = Path("fixtures/merchant_policy.json")
    aliases_path: Path = Path("fixtures/aliases.json")
    approved_policy_source: str = "file"
    mcp_host: str = "127.0.0.1"
    port: int = 8000
    public_base_url: str | None = None
    fresh_days: int = 30
    max_age_days: int = 90
    max_results: int = 5
    request_timeout_ms: int = 2000
    db_timeout_ms: int = 750
    rate_limit_rpm: int = 60
    tool_metadata_variant: str = "baseline"
    log_level: str = "INFO"
    analytics_enabled: bool = True
    analytics_database_url: str | None = None
    ops_token: str | None = None

    @classmethod
    def from_env(cls) -> Settings:
        database_url = _required("DATABASE_URL")
        serving_url = os.getenv("SERVING_DATABASE_URL", database_url)
        data_mode = os.getenv("DATA_MODE", "fixture")
        if data_mode not in {"fixture", "approved"}:
            raise ConfigError("DATA_MODE must be fixture or approved")
        approved_policy_source = os.getenv("APPROVED_POLICY_SOURCE", "file")
        if approved_policy_source not in {"file", "active_snapshot"}:
            raise ConfigError("APPROVED_POLICY_SOURCE must be file or active_snapshot")

        max_results = _int_env("MAX_RESULTS", 5)
        if not 1 <= max_results <= 10:
            raise ConfigError("MAX_RESULTS must be between 1 and 10")

        fresh_days = _int_env("FRESH_DAYS", 30)
        max_age_days = _int_env("MAX_AGE_DAYS", 90)
        if fresh_days < 0 or max_age_days < fresh_days:
            raise ConfigError("FRESH_DAYS/MAX_AGE_DAYS are invalid")

        public_base_url = _origin_env("PUBLIC_BASE_URL")
        if data_mode == "approved" and public_base_url and "localhost" in public_base_url:
            raise ConfigError("PUBLIC_BASE_URL cannot be localhost in approved mode")

        return cls(
            database_url=database_url,
            serving_database_url=serving_url,
            data_mode=data_mode,
            source_policy_path=Path(os.getenv("SOURCE_POLICY_PATH", "fixtures/source_policy.json")),
            merchant_policy_path=Path(
                os.getenv("MERCHANT_POLICY_PATH", "fixtures/merchant_policy.json")
            ),
            aliases_path=Path(os.getenv("ALIASES_PATH", "fixtures/aliases.json")),
            approved_policy_source=approved_policy_source,
            mcp_host=os.getenv("MCP_HOST", "127.0.0.1"),
            port=_int_env("PORT", 8000),
            public_base_url=public_base_url,
            fresh_days=fresh_days,
            max_age_days=max_age_days,
            max_results=max_results,
            request_timeout_ms=_int_env("REQUEST_TIMEOUT_MS", 2000),
            db_timeout_ms=_int_env("DB_TIMEOUT_MS", 750),
            rate_limit_rpm=_int_env("RATE_LIMIT_RPM", 60),
            tool_metadata_variant=os.getenv("TOOL_METADATA_VARIANT", "baseline"),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            analytics_enabled=_bool_env("ANALYTICS_ENABLED", True),
            analytics_database_url=os.getenv("ANALYTICS_DATABASE_URL", database_url),
            ops_token=os.getenv("OPS_TOKEN") or None,
        )


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ConfigError(f"{name} is required")
    return value


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigError(f"{name} must be an integer") from exc


def _bool_env(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    value = raw.strip().casefold()
    if value in {"1", "true", "yes", "on"}:
        return True
    if value in {"0", "false", "no", "off"}:
        return False
    raise ConfigError(f"{name} must be a boolean")


def _origin_env(name: str) -> str | None:
    """A bare origin such as https://mcp.example.com, without a trailing slash."""
    value = os.getenv(name, "").strip().rstrip("/")
    if not value:
        return None
    # Published inside instructions that AI agents follow, so allow nothing else.
    if not re.fullmatch(r"https?://[A-Za-z0-9.-]+(:[0-9]+)?", value):
        raise ConfigError(f"{name} must be a bare origin such as https://mcp.example.com")
    return value
