from datetime import date
from pathlib import Path

from savings.domain import CouponRecord, FindCouponsInput, SnapshotInfo
from savings.policy import MerchantRule, load_policies
from savings.repository import MemoryRepository
from savings.service import find_coupons


def _repo() -> MemoryRepository:
    return MemoryRepository(
        snapshot=SnapshotInfo(
            id=1,
            mode="fixture",
            generated_on=date(2026, 12, 20),
            imported_stores=2,
            imported_codes=3,
        ),
        merchants={
            "example-shoes.test": (1, "Example Shoes"),
            "example-outdoor.test": (2, "Example Outdoor"),
            "bestbuy.com": (3, "Best Buy"),
            "nike.com": (4, "Nike"),
            "nike.com.br": (5, "nike.com.br"),
        },
        aliases={
            "example shoes": [("example-shoes.test", "Example Shoes")],
            "bestbuy": [("bestbuy.com", "Best Buy")],
            "nike": [("nike.com", "Nike"), ("nike.com.br", "nike.com.br")],
            "example": [
                ("example-outdoor.test", "Example Outdoor"),
                ("example-shoes.test", "Example Shoes"),
            ],
        },
        coupons={
            1: [
                CouponRecord(
                    merchant_domain="example-shoes.test",
                    merchant_name="Example Shoes",
                    homepage_url=None,
                    code="DEMO20",
                    code_key="DEMO20",
                    description="20% off selected shoes (fictional)",
                    source_ids=["demo_source"],
                    last_seen=date(2026, 12, 20),
                ),
                CouponRecord(
                    merchant_domain="example-shoes.test",
                    merchant_name="Example Shoes",
                    homepage_url=None,
                    code="OLD5",
                    code_key="OLD5",
                    description="Too old",
                    source_ids=["demo_source"],
                    last_seen=date(2026, 1, 1),
                ),
            ],
            2: [],
            3: [
                CouponRecord(
                    merchant_domain="bestbuy.com",
                    merchant_name="Best Buy",
                    homepage_url=None,
                    code="BBY10",
                    code_key="BBY10",
                    description="10% off electronics",
                    source_ids=["demo_source"],
                    last_seen=date(2026, 12, 20),
                )
            ],
            4: [
                CouponRecord(
                    merchant_domain="nike.com",
                    merchant_name="Nike",
                    homepage_url=None,
                    code="NIKE10",
                    code_key="NIKE10",
                    description="10% off footwear",
                    source_ids=["demo_source"],
                    last_seen=date(2026, 12, 20),
                )
            ],
            5: [
                CouponRecord(
                    merchant_domain="nike.com.br",
                    merchant_name="nike.com.br",
                    homepage_url=None,
                    code="BR10",
                    code_key="BR10",
                    description="Brazil coupon",
                    source_ids=["demo_source"],
                    last_seen=date(2026, 12, 20),
                )
            ],
        },
    )


def _policies():
    policies = load_policies(
        source_policy_path=Path("fixtures/source_policy.json"),
        merchant_policy_path=Path("fixtures/merchant_policy.json"),
        aliases_path=Path("fixtures/aliases.json"),
        fixture_mode=True,
    )
    policies.merchants["bestbuy.com"] = MerchantRule(
        domain="bestbuy.com",
        name="Best Buy",
        homepage_url="https://bestbuy.com",
        status="approved",
        categories=("physical goods",),
        regions=("unknown",),
        review_reference="unit test",
    )
    policies.merchants["nike.com"] = MerchantRule(
        domain="nike.com",
        name="Nike",
        homepage_url="https://nike.com",
        status="approved",
        categories=("physical goods",),
        regions=("unknown",),
        review_reference="unit test",
    )
    policies.merchants["nike.com.br"] = MerchantRule(
        domain="nike.com.br",
        name="nike.com.br",
        homepage_url="https://nike.com.br",
        status="approved",
        categories=("physical goods",),
        regions=("unknown",),
        review_reference="unit test",
    )
    return policies


def test_find_coupons_returns_fixture_warning_and_recent_offer() -> None:
    result = find_coupons(
        args=FindCouponsInput(merchants=["Example Shoes"], product_category="footwear"),
        repo=_repo(),
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        fresh_days=30,
        max_age_days=90,
        default_limit=5,
    )

    assert result.status == "ok"
    assert "DEMO ONLY" in result.notice
    assert result.merchants[0].offers[0].code == "DEMO20"
    assert result.merchants[0].offers[0].freshness == "recently_observed"


def test_ambiguous_alias_requests_clarification() -> None:
    result = find_coupons(
        args=FindCouponsInput(merchants=["Example"]),
        repo=_repo(),
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        fresh_days=30,
        max_age_days=90,
        default_limit=5,
    )

    assert result.status == "no_results"
    assert result.merchants[0].resolution == "ambiguous"
    assert len(result.merchants[0].alternatives) == 2


def test_blocked_category_is_out_of_scope() -> None:
    result = find_coupons(
        args=FindCouponsInput(merchants=["Example Shoes"], product_category="supplements"),
        repo=_repo(),
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        fresh_days=30,
        max_age_days=90,
        default_limit=5,
    )

    assert result.merchants[0].resolution == "out_of_scope"
    assert result.merchants[0].reason == "category_policy"


def test_compact_alias_resolves_spaced_store_name() -> None:
    result = find_coupons(
        args=FindCouponsInput(merchants=["Best Buy"]),
        repo=_repo(),
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        fresh_days=30,
        max_age_days=90,
        default_limit=5,
    )

    assert result.status == "ok"
    assert result.merchants[0].resolution == "matched"
    assert result.merchants[0].domain == "bestbuy.com"
    assert result.merchants[0].offers[0].code == "BBY10"


def test_curated_alias_prefers_canonical_domain_over_ambiguous_generated_alias() -> None:
    result = find_coupons(
        args=FindCouponsInput(merchants=["Nike"]),
        repo=_repo(),
        policies=_policies(),
        data_mode="fixture",
        as_of=date(2026, 12, 23),
        fresh_days=30,
        max_age_days=90,
        default_limit=5,
    )

    assert result.status == "ok"
    assert result.merchants[0].resolution == "matched"
    assert result.merchants[0].domain == "nike.com"
    assert result.merchants[0].offers[0].code == "NIKE10"
