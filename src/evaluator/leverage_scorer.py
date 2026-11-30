"""Negotiation Leverage Index (NLI) & Hiring Desperation Scorer.

Directly cherry-picks and translates market intelligence principles from the DACH
data job market lakehouse (age distribution, stale employers, agency comparison)
into actionable pricing power, rate headroom, and ghost-job detection for elite contractors.
"""

from typing import Any
from src.models.evaluation import NegotiationLeverage
from src.models.lead import ContractLead
from src.models.user_profile import UserProfile


class NegotiationLeverageScorer:
    """Calculates Negotiation Leverage Index (NLI, 0-100) and rate headroom."""

    RARE_HIGH_LEVERAGE_SKILLS = {
        "genai", "llm", "llmops", "rag", "langchain", "llama",
        "sox", "itgc", "ciso", "finma", "mas trm", "bacen",
        "rust", "distributed systems", "kafka", "flink", "clickhouse",
        "ir35", "fractional cto", "interim head", "lakehouse"
    }

    @classmethod
    def evaluate(
        cls,
        lead: ContractLead | dict[str, Any],
        profile: UserProfile | dict[str, Any] | None = None,
    ) -> NegotiationLeverage:
        """Score negotiation leverage, hiring desperation, and rate headroom."""
        # Unpack lead attributes
        if isinstance(lead, dict):
            age_days = int(lead.get("age_days", 0))
            is_agency = bool(lead.get("is_agency", False))
            agency_name = lead.get("agency_name")
            skills = [str(s).lower() for s in (lead.get("skills_detected") or [])]
            company = str(lead.get("company", "Company"))
            daily_rate = float(lead.get("daily_rate_eur") or 0.0)
            full_text = f"{lead.get('title', '')} {lead.get('full_description', '')}".lower()
        else:
            age_days = int(lead.age_days)
            is_agency = bool(lead.is_agency)
            agency_name = lead.agency_name
            skills = [str(s).lower() for s in (lead.skills_detected or [])]
            company = str(lead.company)
            daily_rate = float(lead.compensation.daily_rate_eur or 0.0)
            full_text = f"{lead.title} {lead.full_description}".lower()

        # Resolve candidate baseline rate
        prof_data = profile.model_dump() if hasattr(profile, "model_dump") else (profile or {})
        target_day_rate = float(prof_data.get("target_day_rate_eur") or 750.0)
        base_rate = daily_rate if daily_rate >= 400.0 else target_day_rate

        leverage_score = 50
        rate_headroom_pct = 0.0
        urgency_tier = "standard"
        is_ghost_risk = False
        factors: list[str] = []
        urgency_badge = "Standard Active"

        # 1. Posting Age & Market Desperation Evaluation
        if age_days <= 3:
            urgency_tier = "immediate_strike"
            leverage_score += 30
            rate_headroom_pct += 10.0
            urgency_badge = "⚡ Immediate Strike (<72h)"
            factors.append("First 72-hour window: Early applicants get 4x higher executive interview conversion.")
        elif 30 <= age_days <= 90:
            urgency_tier = "acute_desperation"
            if not is_agency:
                leverage_score += 35
                rate_headroom_pct += 25.0
                urgency_badge = "🔥 Acute Desperation (+25% Leverage)"
                factors.append(f"Direct employer unfulfilled for {age_days} days: Acute delivery bottleneck creates peak rate negotiation leverage.")
            else:
                leverage_score += 20
                rate_headroom_pct += 15.0
                urgency_badge = "🔥 Agency Urgency (+15% Leverage)"
                factors.append(f"Agency mandate open {age_days} days: Intermediary under pressure to present client-ready candidate.")
        elif 4 <= age_days < 30:
            urgency_tier = "standard"
            leverage_score += 15
            rate_headroom_pct += 10.0
            urgency_badge = "Standard Active"
            factors.append(f"Posting active for {age_days} days: Normal recruitment evaluation cycle.")
        elif 91 <= age_days <= 180:
            if is_agency:
                urgency_tier = "standard"
                leverage_score -= 10
                rate_headroom_pct += 0.0
                urgency_badge = "⚠️ Stale Agency Pool"
                factors.append(f"Agency posting open {age_days} days: Likely evergreen CV harvesting pool without immediate hiring manager pressure.")
            else:
                urgency_tier = "acute_desperation"
                leverage_score += 15
                rate_headroom_pct += 20.0
                urgency_badge = "Delayed Enterprise Mandate"
                factors.append(f"Direct enterprise mandate open {age_days} days: Project timeline at risk; advisory-first positioning required.")
        else:  # age_days > 180
            urgency_tier = "ghost_risk"
            is_ghost_risk = True
            leverage_score -= 30
            rate_headroom_pct = 0.0
            urgency_badge = "⚠️ High Ghost Job Risk"
            factors.append(f"Posting active for {age_days} days (>6 months): High probability of stale ghost posting or unmonitored ATS listing.")

        # 2. Intermediary vs Direct Structure
        if not is_agency:
            leverage_score += 10
            rate_headroom_pct += 5.0
            factors.append("Direct client engagement: 100% of project budget accessible without broker take-rate clipping.")
        else:
            name_str = agency_name or "Staffing Partner"
            factors.append(f"Staffing intermediary ({name_str}): Retains 15-25% placement margin; present margin-friendly B2B day rate.")

        # 3. Niche Skill Scarcity Power
        niche_matches = [
            skill for skill in skills
            if any(rare in skill for rare in cls.RARE_HIGH_LEVERAGE_SKILLS)
        ]
        # Also check full text for rare regulatory or stack anchors
        text_matches = [
            rare for rare in ["finma", "sox", "bacen", "mas trm", "outside ir35", "llmops"]
            if rare in full_text
        ]
        all_niche_signals = set(niche_matches + text_matches)

        if all_niche_signals:
            leverage_score += min(15, len(all_niche_signals) * 5)
            rate_headroom_pct += min(10.0, len(all_niche_signals) * 3.0)
            factors.append(f"Scarcity premium ({', '.join(sorted(list(all_niche_signals))[:3])}): High technical scarcity commands rate premium.")

        # Final score bounding
        final_score = max(10, min(100, leverage_score))
        suggested_rate = round(base_rate * (1.0 + (rate_headroom_pct / 100.0)), 0)

        return NegotiationLeverage(
            leverage_score=final_score,
            urgency_tier=urgency_tier,
            rate_headroom_pct=round(rate_headroom_pct, 1),
            suggested_bid_rate_eur=suggested_rate,
            time_on_market_days=age_days,
            is_ghost_risk=is_ghost_risk,
            leverage_factors=factors,
            urgency_badge=urgency_badge,
        )
