from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast

from .normalize import normalize_alias, normalize_domain


class PolicyError(ValueError):
    pass


@dataclass(frozen=True)
class SourceRule:
    source_id: str
    status: str
    evidence: str
    scope: tuple[str, ...]
    approver: str
    effective_date: str

    @property
    def can_serve(self) -> bool:
        required = {"storage", "display", "derived_fields"}
        return self.status == "approved" and required.issubset(set(self.scope))


@dataclass(frozen=True)
class MerchantRule:
    domain: str
    name: str
    homepage_url: str | None
    status: str
    categories: tuple[str, ...]
    regions: tuple[str, ...]
    review_reference: str

    @property
    def approved(self) -> bool:
        return self.status == "approved"


@dataclass(frozen=True)
class Policies:
    sources: dict[str, SourceRule]
    merchants: dict[str, MerchantRule]
    aliases: dict[str, tuple[str, ...]]
    source_policy_sha256: str
    merchant_policy_sha256: str

    def source_ids_allowed(self, source_ids: list[str]) -> bool:
        return bool(source_ids) and all(
            self.sources.get(source_id, _DENIED).can_serve for source_id in source_ids
        )

    def merchant_allowed(self, domain: str) -> bool:
        rule = self.merchants.get(domain)
        return bool(rule and rule.approved)

    def category_allowed(self, domain: str, category: str | None) -> bool:
        rule = self.merchants.get(domain)
        if not rule or not rule.approved:
            return False
        if category is None:
            return True
        normalized = normalize_alias(category)
        return normalized in {normalize_alias(item) for item in rule.categories}

    def country_allowed(self, domain: str, country: str | None) -> bool:
        rule = self.merchants.get(domain)
        if not rule or not rule.approved or country is None:
            return bool(rule and rule.approved)
        return "unknown" in rule.regions or country in rule.regions


_DENIED = SourceRule(
    source_id="__missing__",
    status="denied",
    evidence="missing policy entry",
    scope=(),
    approver="",
    effective_date="",
)


def load_policies(
    *,
    source_policy_path: Path,
    merchant_policy_path: Path,
    aliases_path: Path,
    fixture_mode: bool,
) -> Policies:
    source_data = _load_json_file(source_policy_path)
    merchant_data = _load_json_file(merchant_policy_path)
    aliases_data = _load_json_file(aliases_path)

    sources = {
        source_id: SourceRule(
            source_id=source_id,
            status=str(rule.get("status", "denied")),
            evidence=str(rule.get("evidence", "")),
            scope=tuple(str(item) for item in rule.get("scope", [])),
            approver=str(rule.get("approver", "")),
            effective_date=str(rule.get("effective_date", "")),
        )
        for source_id, rule in _mapping(source_data, "sources").items()
    }

    merchants: dict[str, MerchantRule] = {}
    for raw_domain, rule in _mapping(merchant_data, "merchants").items():
        domain = normalize_domain(raw_domain, fixture_mode=fixture_mode)
        homepage_url = rule.get("homepage_url")
        if homepage_url is not None and (
            not isinstance(homepage_url, str) or not homepage_url.startswith("https://")
        ):
            raise PolicyError(f"{domain} homepage_url must be nullable HTTPS")
        merchants[domain] = MerchantRule(
            domain=domain,
            name=str(rule["name"]),
            homepage_url=homepage_url,
            status=str(rule.get("status", "denied")),
            categories=tuple(normalize_alias(str(item)) for item in rule.get("categories", [])),
            regions=tuple(str(item) for item in rule.get("regions", ["unknown"])),
            review_reference=str(rule.get("review_reference", "")),
        )

    aliases: dict[str, tuple[str, ...]] = {}
    for alias, domains in _mapping(aliases_data, "aliases").items():
        if not isinstance(domains, list) or not domains:
            raise PolicyError("aliases must map to non-empty domain arrays")
        aliases[normalize_alias(alias)] = tuple(
            normalize_domain(domain, fixture_mode=fixture_mode) for domain in domains
        )

    return Policies(
        sources=sources,
        merchants=merchants,
        aliases=aliases,
        source_policy_sha256=sha256_file(source_policy_path),
        merchant_policy_sha256=sha256_file(merchant_policy_path),
    )


def load_active_snapshot_policies(*, conn: Any, snapshot_id: int) -> Policies:
    """Build a runtime policy from the already-active approved snapshot.

    This is for production smoke serving where a separate generated policy file is
    too large and not durable. It does not import data or change activation state.
    """
    source_rows = conn.execute(
        """
        SELECT DISTINCT source_id
          FROM coupon c
          CROSS JOIN unnest(c.source_ids) AS source_id
         WHERE c.snapshot_id = %s
         ORDER BY source_id
        """,
        (snapshot_id,),
    ).fetchall()
    merchant_rows = conn.execute(
        """
        SELECT DISTINCT m.domain, m.display_name
          FROM coupon c
          JOIN merchant m ON m.id = c.merchant_id
         WHERE c.snapshot_id = %s
         ORDER BY m.domain
        """,
        (snapshot_id,),
    ).fetchall()

    sources = {
        str(cast(dict[str, Any], row)["source_id"]): SourceRule(
            source_id=str(cast(dict[str, Any], row)["source_id"]),
            status="approved",
            evidence=f"active approved database snapshot {snapshot_id}",
            scope=("storage", "display", "derived_fields"),
            approver="operator-approved-runtime",
            effective_date="active_snapshot",
        )
        for row in source_rows
    }
    merchants = {
        str(cast(dict[str, Any], row)["domain"]): MerchantRule(
            domain=str(cast(dict[str, Any], row)["domain"]),
            name=str(cast(dict[str, Any], row)["display_name"]),
            homepage_url=f"https://{cast(dict[str, Any], row)['domain']}",
            status="approved",
            categories=("physical goods",),
            regions=("unknown",),
            review_reference=f"active approved database snapshot {snapshot_id}",
        )
        for row in merchant_rows
    }
    if not sources or not merchants:
        raise PolicyError(f"active snapshot {snapshot_id} has no servable policy rows")

    source_policy_sha256 = _digest_items(sorted(sources))
    merchant_policy_sha256 = _digest_items(sorted(merchants))
    return Policies(
        sources=sources,
        merchants=merchants,
        aliases={},
        source_policy_sha256=source_policy_sha256,
        merchant_policy_sha256=merchant_policy_sha256,
    )


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _digest_items(items: list[str]) -> str:
    digest = hashlib.sha256()
    for item in items:
        digest.update(item.encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()


def _load_json_file(path: Path) -> Any:
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise PolicyError(f"cannot load policy {path}: {exc}") from exc


def _mapping(data: Any, key: str) -> dict[str, Any]:
    if not isinstance(data, dict) or not isinstance(data.get(key), dict):
        raise PolicyError(f"policy missing mapping {key}")
    return cast(dict[str, Any], data[key])
