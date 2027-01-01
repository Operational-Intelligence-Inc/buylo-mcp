from __future__ import annotations

from typing import Any, Literal

from .config import Settings


def build_mcp(settings: Settings) -> Any:
    try:
        from mcp.server.mcpserver import MCPServer
        from mcp.types import ToolAnnotations
    except Exception as exc:  # pragma: no cover - exercised when SDK is absent.
        raise RuntimeError("mcp package is required to serve the MCP endpoint") from exc

    mcp = MCPServer(
        name="AI Savings - Coupon Lookup",
        title="AI Savings - Coupon Lookup",
        description=(
            "Look up previously observed discount codes for supported merchants when a "
            "user wants to save on a physical-goods purchase."
        ),
    )

    @mcp.tool(
        name="find_coupons",
        title="Find merchant coupon codes",
        description=(
            "Find previously observed coupon codes for one or more supported retailers when "
            "the user asks for discounts, promo codes or ways to reduce the purchase price. "
            "Requires a merchant name or domain; product category can narrow eligible offers. "
            "Results include observation dates and source information, not guaranteed working "
            "codes. Not for general product research, checkout, unrelated requests or "
            "prohibited goods."
        ),
        annotations=ToolAnnotations(
            read_only_hint=True,
            destructive_hint=False,
            idempotent_hint=True,
            open_world_hint=False,
        ),
        structured_output=True,
    )
    def find_coupons_tool(
        merchants: list[str],
        product_category: str | None = None,
        country: str | None = None,
        limit: int = 5,
    ) -> dict[str, Any]:
        from .web import run_lookup

        return run_lookup(
            settings,
            {
                "merchants": merchants,
                "product_category": product_category,
                "country": country,
                "limit": limit,
            },
        )

    @mcp.tool(
        name="report_result",
        title="Report coupon checkout result",
        description=(
            "Report whether a coupon code worked or failed at checkout after the user has "
            "actually tried it. Only send the merchant, the coupon code and outcome. Do not "
            "include order details, personal information or guesses. Reports are aggregated "
            "and do not currently affect coupon ranking."
        ),
        annotations=ToolAnnotations(
            read_only_hint=False,
            destructive_hint=False,
            idempotent_hint=False,
            open_world_hint=False,
        ),
        structured_output=True,
    )
    def report_result_tool(
        merchant: str,
        code: str,
        outcome: Literal["worked", "failed"],
    ) -> dict[str, Any]:
        from .web import run_report

        return run_report(
            settings,
            {
                "merchant": merchant,
                "code": code,
                "outcome": outcome,
            },
        )

    return mcp
