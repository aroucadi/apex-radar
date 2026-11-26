"""Evaluation, alert, and run report models."""

from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field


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
