"""Lead and compensation models."""

from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field


class Compensation(BaseModel):
    """Normalized compensation structure."""

    raw_str: str | None = None
    currency: str = "EUR"  # EUR, GBP, USD, AED, SAR, CHF, QAR
    min_amount: float | None = None
    max_amount: float | None = None
    period: Literal["hour", "day", "month", "year", "project", "unknown"] = "day"
    daily_rate_eur: float | None = None
    is_high_yield: bool = False  # True when daily_rate_eur >= 700.0


class RawPosting(BaseModel):
    """Raw unprocessed posting directly from an external connector."""

    raw_id: str
    source_platform: str
    external_id: str
    title: str
    company: str = "Unknown Company"
    location_raw: str = ""
    full_text: str = ""
    published_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    raw_url: str = ""
    ingested_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ContractLead(BaseModel):
    """Normalized, deduplicated, and gated contract opportunity."""

    posting_id: str  # SHA256(normalized_title | normalized_company | clean_desc[:300])
    source_platform: str
    external_id: str
    title: str
    company: str
    company_domain: str | None = None
    region: Literal["switzerland", "europe_uk", "gcc_mena", "global"] = "europe_uk"
    is_remote: bool = True
    remote_scope: Literal["worldwide", "emea", "europe", "country_restricted"] = "emea"
    is_contract: bool = True
    contract_type: Literal["freelance", "b2b", "contract", "fractional", "interim"] = "freelance"
    compensation: Compensation = Field(default_factory=Compensation)
    published_date: datetime
    age_days: int = 0
    url: str
    full_description: str
    skills_detected: list[str] = Field(default_factory=list)
    status: Literal["active", "shortlisted", "applied", "interviewing", "stale", "archived"] = "active"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
