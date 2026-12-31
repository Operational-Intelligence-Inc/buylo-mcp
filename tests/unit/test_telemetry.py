from datetime import date
from typing import Any

from savings.domain import FindCouponsInput, FindCouponsOutput, MerchantResult, Offer
from savings.telemetry import record_coupon_query


class _Row:
    def fetchone(self) -> dict[str, int]:
        return {"id": 123}


class _Conn:
    def __init__(self) -> None:
        self.executed: list[tuple[str, tuple[Any, ...]]] = []
        self.many: list[tuple[str, list[tuple[Any, ...]]]] = []

    def execute(self, sql: str, params: tuple[Any, ...]) -> _Row:
        self.executed.append((sql, params))
        return _Row()

    def cursor(self) -> "_Conn":
        return self

    def __enter__(self) -> "_Conn":
        return self

    def __exit__(self, *_: object) -> None:
        return None

    def executemany(self, sql: str, params: list[tuple[Any, ...]]) -> None:
        self.many.append((sql, params))


def test_record_coupon_query_stores_bounded_analytics_only() -> None:
    conn = _Conn()
    args = FindCouponsInput(
        merchants=["https://adidas.com/path?<script>"],
        product_category="running shoes <private>",
        country="US",
    )
    output = FindCouponsOutput(
        status="ok",
        data_mode="approved",
        dataset_generated_on=date(2026, 12, 30),
        as_of=date(2026, 12, 31),
        notice="Observed dates do not guarantee a coupon works.",
        merchants=[
            MerchantResult(
                requested_merchant="https://adidas.com/path?<script>",
                resolution="matched",
                name="adidas.com",
                domain="adidas.com",
                homepage_url="https://adidas.com",
                reason=None,
                alternatives=[],
                offers=[
                    Offer(
                        code="SECRET_CODE_SHOULD_NOT_BE_LOGGED",
                        description="description should not be logged",
                        source_ids=["couponfollow"],
                        last_seen=date(2026, 12, 30),
                        freshness="recently_observed",
                        verification_status="unverified",
                        expires_on=None,
                        region="unknown",
                        eligibility_note="Product and regional eligibility not confirmed.",
                    )
                ],
            )
        ],
    )

    record_coupon_query(conn=conn, args=args, output=output, snapshot_id=4)

    event_params = conn.executed[0][1]
    merchant_params = conn.many[0][1][0]
    combined = repr(event_params) + repr(merchant_params)
    assert event_params == ("approved", 4, "ok", "running shoes private", "US", 1, 1)
    assert merchant_params == (
        123,
        0,
        "https://adidas.com/path script",
        "matched",
        "adidas.com",
        "adidas.com",
        None,
        1,
    )
    assert "SECRET_CODE_SHOULD_NOT_BE_LOGGED" not in combined
    assert "description should not be logged" not in combined
