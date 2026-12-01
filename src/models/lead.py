"""Lead and compensation models."""

from datetime import datetime, timezone
from typing import Any, Literal
from pydantic import BaseModel, Field


class Compensation(BaseModel):
    """Normalized compensation structure (daily rate or annual salary)."""

    raw_str: str | None = None
    currency: str = "EUR"  # EUR, GBP, USD, AED, SAR, CHF, QAR
    min_amount: float | None = None
    max_amount: float | None = None
    period: Literal["hour", "day", "month", "year", "project", "unknown"] = "day"
    daily_rate_eur: float | None = None
    annual_eur: float | None = None
    is_high_yield: bool = False  # True when daily_rate_eur >= 700.0 or annual_eur >= 120,000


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
    """Normalized opportunity across contracts, permanent, remote, hybrid, and onsite."""

    posting_id: str
    source_platform: str
    external_id: str
    title: str
    company: str
    company_domain: str | None = None
    region: str = "europe_uk"  # switzerland, europe_uk, gcc_mena, global
    location_city: str = ""
    location_country: str = ""
    location_raw: str = ""
    workplace_type: Literal["remote", "hybrid", "onsite"] = "remote"
    is_remote: bool = True
    remote_scope: str = "emea"
    is_contract: bool = True
    contract_type: str = "freelance"  # freelance, b2b, contract, fractional, interim, permanent, full_time
    industry_domain: str = "General"  # Audit & Risk, Finance, AI & Data, Engineering, Operations, Healthcare, Legal
    compensation: Compensation = Field(default_factory=Compensation)
    published_date: datetime
    age_days: int = 0
    url: str
    full_description: str
    skills_detected: list[str] = Field(default_factory=list)
    is_agency: bool = False
    agency_name: str | None = None
    leverage: dict[str, Any] | None = None
    decision_maker: dict[str, Any] | None = None
    status: str = "active"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
