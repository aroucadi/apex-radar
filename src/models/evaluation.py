"""Evaluation, alert, and run report models."""

from datetime import datetime, timezone
from typing import Any, Literal
from pydantic import BaseModel, Field


class NegotiationLeverage(BaseModel):
    """Negotiation Leverage Index (NLI) & hiring urgency telemetry."""

    leverage_score: int = Field(default=50, ge=0, le=100)
    urgency_tier: Literal["immediate_strike", "acute_desperation", "standard", "ghost_risk"] = "standard"
    rate_headroom_pct: float = 0.0  # e.g. 25.0 (+25% rate negotiation headroom)
    suggested_bid_rate_eur: float | None = None
    time_on_market_days: int = 0
    is_ghost_risk: bool = False
    leverage_factors: list[str] = Field(default_factory=list)
    urgency_badge: str = "Standard"


class DecisionMakerTarget(BaseModel):
    """Target Economic Buyer and LinkedIn X-Ray query."""

    suggested_titles: list[str] = Field(default_factory=list)
    department: str = "Technology"
    linkedin_search_query: str = ""
    outreach_rationale: str = ""


class StrikeCadence(BaseModel):
    """3-Touch Executive Strike Sequence and Agency Negotiation Shield."""

    touch_1_inmail: dict[str, str] = Field(default_factory=dict)
    touch_2_diagnostic: dict[str, str] = Field(default_factory=dict)
    touch_3_proof: dict[str, str] = Field(default_factory=dict)
    agency_margin_shield: str | None = None


class DealInteraction(BaseModel):
    """Executive deal pipeline interaction tracking."""

    user_id: str
    posting_id: str
    stage: str = "discovered"  # discovered, shortlisted, strike_dispatched, discovery_call, under_negotiation, won, ghosted, rejected_bad_fit, rejected_rate_low
    notes: str = ""
    actual_rate_eur: float | None = None
    feedback_reason: str | None = None
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class MatchEvaluation(BaseModel):
    """Semantic evaluation result against candidate profile."""

    evaluation_id: str
    posting_id: str
    user_id: str = "default"
    fit_score: int = Field(ge=0, le=100)
    tier: Literal["Tier-A", "Tier-B", "Tier-C"]
    target_persona: str = "AI Delivery Lead"
    matched_strengths: list[str] = Field(default_factory=list)
    concerns_or_gaps: list[str] = Field(default_factory=list)
    outreach_hook: str = ""
    evaluator_model: str = "rule-fallback"
    leverage: NegotiationLeverage | None = None
    decision_maker: DecisionMakerTarget | None = None
    cadence: StrikeCadence | None = None
    evaluated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class TelegramAlert(BaseModel):
    """Alert message dispatched to Telegram."""

    alert_id: str
    posting_id: str
    channel: str = "telegram"
    status: Literal["sent", "failed", "skipped"] = "sent"
    message_payload: str
    sent_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SyncRunReport(BaseModel):
    """Summary telemetry of a full radar sync run."""

    run_id: str
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None
    raw_fetched: int = 0
    gated_passed: int = 0
    deduplicated: int = 0
    tier_a_count: int = 0
    tier_b_count: int = 0
    alerts_sent: int = 0
    status: Literal["running", "success", "partial", "error"] = "running"
    errors: list[str] = Field(default_factory=list)
