from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

DataMode = Literal["fixture", "approved"]
Status = Literal["ok", "partial", "no_results", "needs_clarification", "out_of_scope"]
Resolution = Literal["matched", "ambiguous", "not_found", "out_of_scope"]
Freshness = Literal["recently_observed", "stale_unverified"]
ReportOutcome = Literal["worked", "failed"]
ReportReason = Literal[
    "no_active_snapshot",
    "merchant_not_found",
    "ambiguous_merchant",
    "merchant_policy",
    "code_not_found",
    "backend_unavailable",
]


class FindCouponsInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    merchants: list[str] = Field(min_length=1, max_length=5)
    product_category: str | None = Field(default=None, max_length=100)
    country: str | None = Field(default=None, pattern=r"^[A-Z]{2}$")
    limit: int = Field(default=5, ge=1, le=10)


class Alternative(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    domain: str


class Offer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    description: str | None
    source_ids: list[str]
    last_seen: date | None
    freshness: Freshness
    verification_status: Literal["unverified", "verified", "invalid"]
    expires_on: date | None
    region: str
    eligibility_note: str


class MerchantResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    requested_merchant: str
    resolution: Resolution
    name: str | None
    domain: str | None
    homepage_url: str | None
    reason: str | None
    alternatives: list[Alternative]
    offers: list[Offer]


class FindCouponsOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Status
    data_mode: DataMode
    dataset_generated_on: date | None
    as_of: date
    merchants: list[MerchantResult]
    notice: str


class ReportResultInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    merchant: str = Field(min_length=1, max_length=253)
    code: str = Field(min_length=1, max_length=128)
    outcome: ReportOutcome


class ReportResultOutput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    recorded: bool
    reason: ReportReason | None
    notice: str


class CouponRecord(BaseModel):
    merchant_domain: str
    merchant_name: str
    homepage_url: str | None
    code: str
    code_key: str
    description: str | None
    source_ids: list[str]
    last_seen: date
    expires_on: date | None = None
    verification_status: Literal["unverified", "verified", "invalid"] = "unverified"


class SnapshotInfo(BaseModel):
    id: int
    mode: DataMode
    generated_on: date
    imported_stores: int
    imported_codes: int
