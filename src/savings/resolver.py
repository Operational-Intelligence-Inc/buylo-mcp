from __future__ import annotations

from dataclasses import dataclass

from .normalize import NormalizationError, normalize_alias, normalize_domain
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

    matches = [
        (domain, name)
        for domain, name in repo.aliases_for(alias)
        if policies.merchant_allowed(domain)
    ]
    if not matches:
        policy_domains = policies.aliases.get(alias, ())
        if policy_domains:
            approved = [
                (domain, policies.merchants[domain].name)
                for domain in policy_domains
                if policies.merchant_allowed(domain)
            ]
            matches = approved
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
