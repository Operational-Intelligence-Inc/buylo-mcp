from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .normalize import (
    NormalizationError,
    canonical_domain_for_alias,
    compact_alias,
    normalize_alias,
    normalize_domain,
)
from .policy import Policies
from .repository import Repository


@dataclass(frozen=True)
class ResolvedMerchant:
    requested: str
    resolution: str
    merchant_id: int | None = None
    domain: str | None = None
    name: str | None = None
    reason: str | None = None
    alternatives: tuple[tuple[str, str], ...] = ()


def resolve_merchant(
    *,
    repo: Repository,
    policies: Policies,
    requested: str,
    fixture_mode: bool,
) -> ResolvedMerchant:
    try:
        domain = normalize_domain(requested, fixture_mode=fixture_mode)
        if not policies.merchant_allowed(domain):
            return ResolvedMerchant(
                requested=requested, resolution="out_of_scope", reason="merchant_policy"
            )
        merchant = repo.merchant_by_domain(domain)
        if not merchant:
            return ResolvedMerchant(
                requested=requested, resolution="not_found", reason="merchant_not_found"
            )
        merchant_id, name = merchant
        return ResolvedMerchant(
            requested=requested,
            resolution="matched",
            merchant_id=merchant_id,
            domain=domain,
            name=name,
        )
    except NormalizationError:
        pass

    try:
        alias = normalize_alias(requested)
    except NormalizationError:
        return ResolvedMerchant(
            requested=requested, resolution="not_found", reason="merchant_not_found"
        )

    canonical = canonical_domain_for_alias(alias)
    if canonical and policies.merchant_allowed(canonical):
        merchant = repo.merchant_by_domain(canonical)
        if merchant:
            merchant_id, name = merchant
            return ResolvedMerchant(
                requested=requested,
                resolution="matched",
                merchant_id=merchant_id,
                domain=canonical,
                name=name,
            )

    matches: list[tuple[str, str]] = []
    for candidate in _candidate_aliases(alias):
        matches = _matches_for_alias(repo=repo, policies=policies, alias=candidate)
        if matches:
            break
    if len(matches) > 1:
        return ResolvedMerchant(
            requested=requested,
            resolution="ambiguous",
            reason="ambiguous_merchant",
            alternatives=tuple(matches[:5]),
        )
    if not matches:
        return ResolvedMerchant(
            requested=requested, resolution="not_found", reason="merchant_not_found"
        )

    domain, name = matches[0]
    merchant = repo.merchant_by_domain(domain)
    if not merchant:
        return ResolvedMerchant(
            requested=requested, resolution="not_found", reason="merchant_not_found"
        )
    merchant_id, _ = merchant
    return ResolvedMerchant(
        requested=requested,
        resolution="matched",
        merchant_id=merchant_id,
        domain=domain,
        name=name,
    )


def _matches_for_alias(
    *, repo: Repository, policies: Policies, alias: str
) -> list[tuple[str, str]]:
    matches = _dedupe_matches(
        (domain, name)
        for domain, name in repo.aliases_for(alias)
        if policies.merchant_allowed(domain)
    )
    if matches:
        return matches
    return _dedupe_matches(
        (domain, policies.merchants[domain].name)
        for domain in policies.aliases.get(alias, ())
        if policies.merchant_allowed(domain)
    )


def _candidate_aliases(alias: str) -> tuple[str, ...]:
    compact = compact_alias(alias)
    if compact == alias:
        return (alias,)
    return (alias, compact)


def _dedupe_matches(matches: Any) -> list[tuple[str, str]]:
    deduped: dict[str, str] = {}
    for domain, name in matches:
        deduped.setdefault(domain, name)
    return sorted(deduped.items(), key=lambda item: (item[1], item[0]))
