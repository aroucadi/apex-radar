"""Dynamic Profile Scorer & Proposal Synthesizer for Multi-Tenant Contracts & Jobs."""

import hashlib
import re
from typing import Any
from src.config import settings
from src.models.evaluation import MatchEvaluation
from src.models.lead import ContractLead
from src.models.user_profile import UserProfile
from src.pipeline.matcher import SpanBlankingMatcher


class DynamicScorer:
    """Scores opportunities and generates outreach proposals dynamically for any UserProfile and profession."""

    def __init__(
        self,
        profile: UserProfile,
        matcher: SpanBlankingMatcher | None = None,
        negative_keywords: list[str] | None = None,
    ):
        self.profile = profile
        self.matcher = matcher or SpanBlankingMatcher()
        self.negative_keywords = [w.lower().strip() for w in (negative_keywords or []) if w.strip()]

    def evaluate_lead(self, lead: ContractLead | dict[str, Any]) -> MatchEvaluation:
        """Evaluate contract or permanent opportunity dynamically against the active UserProfile."""
        if isinstance(lead, dict):
            loc = lead.get("location_raw") or lead.get("location_city") or ""
            title = lead.get("title", "")
            company = lead.get("company", "")
            desc = lead.get("full_description", "")
            lead_workplace = str(lead.get("workplace_type") or "remote").lower()
            lead_is_remote = bool(lead.get("is_remote", False))
            lead_contract = str(lead.get("contract_type") or "contract").lower()
            lead_ind = str(lead.get("industry_domain") or "General").lower()
            lead_region = str(lead.get("region") or "").lower()
            rate = float(lead.get("daily_rate_eur") or 0.0)
            annual = float(lead.get("annual_eur") or (rate * 220.0 if rate else 0.0))
            p_id = lead.get("posting_id", "unknown")
        else:
            loc = getattr(lead, "location_raw", "") or getattr(lead, "location_city", "") or ""
            title = lead.title
            company = lead.company
            desc = lead.full_description
            lead_workplace = getattr(lead, "workplace_type", "remote").lower()
            lead_is_remote = bool(getattr(lead, "is_remote", False))
            lead_contract = getattr(lead, "contract_type", "contract").lower()
            lead_ind = getattr(lead, "industry_domain", "General").lower()
            lead_region = getattr(lead, "region", "").lower()
            rate = lead.compensation.daily_rate_eur if hasattr(lead, "compensation") and lead.compensation else 0.0
            annual = getattr(lead.compensation, "annual_eur", 0.0) or (rate * 220.0 if rate else 0.0)
            p_id = lead.posting_id

        text = f"{title} {company} {loc} {desc}".lower()

        raw_score = 25  # Baseline

        # 1. Competency / Skill Overlap (Span-blanking matching from candidate CV to eliminate false collisions)
        matched_skills = self.matcher.match_competencies(self.profile.core_competencies, text)
        for _ in matched_skills:
            raw_score += 12

        # 2. Persona / Target Role Match
        best_persona = self.profile.headline
        max_kw_hits = -1
        for p_name, p_data in self.profile.target_personas.items():
            hits = len(self.matcher.match_competencies(p_data.keywords, text))
            if hits > max_kw_hits:
                max_kw_hits = hits
                best_persona = p_data.title

        if max_kw_hits > 0:
            raw_score += min(25, max_kw_hits * 10)

        # 3. Workplace Alignment (Remote vs Hybrid vs Onsite)
        pref_workplaces = [w.lower() for w in (self.profile.preferred_workplace or ["remote", "hybrid", "onsite"])]
        if "any" in pref_workplaces or not pref_workplaces:
            raw_score += 10
        elif lead_workplace in pref_workplaces:
            raw_score += 15
        elif "remote" in pref_workplaces and lead_is_remote:
            raw_score += 15
        else:
            raw_score -= 8  # Penalty if user strictly wants remote and job is strict onsite

        # 4. Engagement Type Match (Contract vs Permanent)
        pref_contracts = [c.lower() for c in (self.profile.preferred_contract_types or ["contract", "freelance", "permanent"])]
        if "any" in pref_contracts or not pref_contracts:
            raw_score += 10
        elif any(pc in lead_contract or lead_contract in pc for pc in pref_contracts):
            raw_score += 15

        # 5. Industry / Domain Alignment
        target_ind = (self.profile.target_industry or "General").lower()
        if target_ind != "general" and (target_ind in lead_ind or lead_ind in target_ind):
            raw_score += 15

        # 6. Compensation Match
        user_rate = float(self.profile.target_day_rate_eur or 700.0)
        user_annual = float(self.profile.target_annual_salary_eur or 120000.0)
        curr_rate = float(rate or 0.0)
        curr_annual = float(annual or 0.0)

        if (curr_rate and curr_rate >= user_rate) or (curr_annual and curr_annual >= user_annual):
            raw_score += 15
        elif curr_rate > 0 and curr_rate >= user_rate * 0.8:
            raw_score += 8

        # 7. Regional Match
        if lead_region in [r.lower() for r in self.profile.preferred_regions]:
            raw_score += 10
            if lead_region == "switzerland" and "switzerland" in [r.lower() for r in self.profile.preferred_regions]:
                raw_score += 5  # Swiss affinity

        # 8. User Learned Negative Keywords Penalty (Closed-Loop Feedback)
        for neg_term in self.negative_keywords:
            if neg_term in text:
                raw_score -= 25

        fit_score = min(100, max(0, raw_score))

        # 9. Tier Determination
        if fit_score >= settings.tier_a_threshold:
            tier = "Tier-A"
        elif fit_score >= settings.tier_b_threshold:
            tier = "Tier-B"
        else:
            tier = "Tier-C"

        # 10. Dynamic Outreach Hook
        hook = self._generate_dynamic_hook(lead, matched_skills, best_persona)

        # 11. Negotiation Leverage & Decision-Maker Intelligence
        from src.evaluator.leverage_scorer import NegotiationLeverageScorer
        from src.evaluator.decision_maker import DecisionMakerIntelligence

        leverage = NegotiationLeverageScorer.evaluate(lead, profile=self.profile)
        decision_maker = DecisionMakerIntelligence.identify_buyer(lead)

        eval_id = f"eval_{self.profile.user_id[:8]}_{hashlib.sha256(p_id.encode('utf-8')).hexdigest()[:12]}"

        return MatchEvaluation(
            evaluation_id=eval_id,
            posting_id=p_id,
            user_id=self.profile.user_id,
            fit_score=fit_score,
            tier=tier,
            target_persona=best_persona,
            matched_strengths=matched_skills[:5] or self.profile.core_competencies[:3],
            concerns_or_gaps=[],
            outreach_hook=hook,
            evaluator_model="dynamic-scorer",
            leverage=leverage,
            decision_maker=decision_maker,
        )

    def _generate_dynamic_hook(self, lead: ContractLead | dict[str, Any], matched_skills: list[str], persona: str) -> str:
        """Synthesizes a compelling 2-sentence executive outreach hook using the user's real achievements."""
        skills_str = ", ".join(matched_skills[:2]) if matched_skills else self.profile.headline
        
        anchor_ach = (
            self.profile.flagship_achievements[0]
            if self.profile.flagship_achievements
            else f"steering senior initiatives in {skills_str}"
        )
        anchor_client = (
            f" at {self.profile.previous_clients_employers[0]}"
            if self.profile.previous_clients_employers
            else ""
        )

        comp_name = lead.get("company", "the client") if isinstance(lead, dict) else getattr(lead, "company", "the client")

        return (
            f"Noticed {comp_name} is seeking leadership in {skills_str} for their initiative. "
            f"Having {anchor_ach.lower().rstrip('.')}{anchor_client}, "
            f"I can step in as an autonomous {persona} to immediately derisk execution and achieve predictable results."
        )

    def generate_pitch_pack(self, lead_dict: dict[str, Any]) -> dict[str, Any]:
        """Generates dynamic strike proposals and interview discovery questions using candidate DNA."""
        from src.evaluator.proposal_generator import StrikeProposalGenerator
        return StrikeProposalGenerator.generate_pitch_pack(lead_dict, profile=self.profile)
