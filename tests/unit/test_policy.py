from typing import Any

from savings.policy import load_active_snapshot_policies


class _Rows:
    def __init__(self, rows: list[dict[str, Any]]) -> None:
        self.rows = rows

    def fetchall(self) -> list[dict[str, Any]]:
        return self.rows


class _Conn:
    def execute(self, sql: str, params: tuple[int]) -> _Rows:
        assert params == (42,)
        if "unnest(c.source_ids)" in sql:
            return _Rows(
                [
                    {"source_id": "couponfollow"},
                    {"source_id": "retailmenot"},
                ]
            )
        return _Rows(
            [
                {"domain": "1800baskets.com", "display_name": "1800baskets.com"},
                {"domain": "example.com", "display_name": "Example"},
            ]
        )


def test_active_snapshot_policy_approves_snapshot_merchants_and_sources() -> None:
    policies = load_active_snapshot_policies(conn=_Conn(), snapshot_id=42)

    assert policies.merchant_allowed("1800baskets.com")
    assert not policies.merchant_allowed("missing.example")
    assert policies.source_ids_allowed(["couponfollow", "retailmenot"])
    assert not policies.source_ids_allowed(["couponfollow", "unknown_source"])
    assert policies.merchants["1800baskets.com"].homepage_url == "https://1800baskets.com"
    assert policies.aliases == {}
