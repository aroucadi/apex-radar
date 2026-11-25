"""Dynamic Profile Scorer & Proposal Synthesizer for Multi-Tenant Contracts & Jobs."""

import hashlib
import re
from typing import Any
from src.config import settings
from src.models.evaluation import MatchEvaluation
from src.models.lead import ContractLead
from src.models.user_profile import UserProfile


class DynamicScorer:
    """Scores opportunities and generates outreach proposals dynamically for any UserProfile and profession."""

    def __init__(self, profile: UserProfile):
        self.profile = profile

    def evaluate_lead(self, lead: ContractLead) -> MatchEvaluation:
        """Evaluate contract or permanent opportunity dynamically against the active UserProfile."""
        loc = getattr(lead, "location_raw", "") or getattr(lead, "location_city", "") or ""
        text = f"{lead.title} {lead.company} {loc} {lead.full_description}".lower()

        raw_score = 25  # Baseline

        # 1. Competency / Skill Overlap (Dynamic from candidate CV, not hardcoded)
        matched_skills = []
        for skill in self.profile.core_competencies:
            if re.search(r"\b" + re.escape(skill.lower()) + r"\b", text):
                matched_skills.append(skill)
                raw_score += 12

        # 2. Persona / Target Role Match
        best_persona = self.profile.headline
        max_kw_hits = -1
        for p_name, p_data in self.profile.target_personas.items():
            hits = sum(1 for kw in p_data.keywords if re.search(r"\b" + re.escape(kw.lower()) + r"\b", text))
            if hits > max_kw_hits:
                max_kw_hits = hits
                best_persona = p_data.title

        if max_kw_hits > 0:
            raw_score += min(25, max_kw_hits * 10)

        # 3. Workplace Alignment (Remote vs Hybrid vs Onsite)
        pref_workplaces = [w.lower() for w in (self.profile.preferred_workplace or ["remote", "hybrid", "onsite"])]
        lead_workplace = getattr(lead, "workplace_type", "remote").lower()
        if "any" in pref_workplaces or not pref_workplaces:
            raw_score += 10
        elif lead_workplace in pref_workplaces:
            raw_score += 15
        elif "remote" in pref_workplaces and lead.is_remote:
            raw_score += 15
        else:
            raw_score -= 8  # Penalty if user strictly wants remote and job is strict onsite

        # 4. Engagement Type Match (Contract vs Permanent)
        pref_contracts = [c.lower() for c in (self.profile.preferred_contract_types or ["contract", "freelance", "permanent"])]
        lead_contract = getattr(lead, "contract_type", "contract").lower()
        if "any" in pref_contracts or not pref_contracts:
            raw_score += 10
        elif any(pc in lead_contract or lead_contract in pc for pc in pref_contracts):
            raw_score += 15

        # 5. Industry / Domain Alignment
        target_ind = (self.profile.target_industry or "General").lower()
        lead_ind = getattr(lead, "industry_domain", "General").lower()
        if target_ind != "general" and (target_ind in lead_ind or lead_ind in target_ind):
            raw_score += 15

        # 6. Compensation Match
        rate = lead.compensation.daily_rate_eur or 0.0
        annual = getattr(lead.compensation, "annual_eur", 0.0) or (rate * 220.0 if rate else 0.0)

        if rate >= self.profile.target_day_rate_eur or (annual and annual >= self.profile.target_annual_salary_eur):
            raw_score += 15
        elif rate > 0 and rate >= self.profile.target_day_rate_eur * 0.8:
            raw_score += 8

        # 7. Regional Match
        if lead.region in self.profile.preferred_regions:
            raw_score += 10
            if lead.region == "switzerland" and "switzerland" in self.profile.preferred_regions:
                raw_score += 5  # Swiss affinity

        fit_score = min(100, max(0, raw_score))

        # 8. Tier Determination
        if fit_score >= settings.tier_a_threshold:
            tier = "Tier-A"
        elif fit_score >= settings.tier_b_threshold:
            tier = "Tier-B"
        else:
            tier = "Tier-C"

        # 9. Dynamic Outreach Hook
        hook = self._generate_dynamic_hook(lead, matched_skills, best_persona)

        eval_id = f"eval_{self.profile.user_id[:8]}_{hashlib.sha256(lead.posting_id.encode('utf-8')).hexdigest()[:12]}"

        return MatchEvaluation(
            evaluation_id=eval_id,
            posting_id=lead.posting_id,
            user_id=self.profile.user_id,
            fit_score=fit_score,
            tier=tier,
            target_persona=best_persona,
            matched_strengths=matched_skills[:5] or self.profile.core_competencies[:3],
            concerns_or_gaps=[],
            outreach_hook=hook,
            evaluator_model="dynamic-scorer",
        )

    def _generate_dynamic_hook(self, lead: ContractLead, matched_skills: list[str], persona: str) -> str:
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

        return (
            f"Noticed {lead.company} is seeking leadership in {skills_str} for their initiative. "
            f"Having {anchor_ach.lower().rstrip('.')}{anchor_client}, "
            f"I can step in as an autonomous {persona} to immediately derisk execution and achieve predictable results."
        )

    def generate_pitch_pack(self, lead_dict: dict[str, Any]) -> dict[str, Any]:
        """Generates dynamic strike proposals and interview discovery questions."""
        company = lead_dict.get("company", "Target Client")
        title = lead_dict.get("title", "Mandate")
        rate = lead_dict.get("daily_rate_eur") or self.profile.target_day_rate_eur
        strengths = lead_dict.get("matched_strengths") or self.profile.core_competencies[:3]

        hook = lead_dict.get("outreach_hook") or self._generate_dynamic_hook(
            ContractLead(**lead_dict) if isinstance(lead_dict, dict) and "posting_id" in lead_dict else None,
            strengths,
            self.profile.headline
        )

        vehicle = (
            self.profile.target_contract_types[0]
            if self.profile.target_contract_types
            else ("Permanent Direct Hire" if "permanent" in getattr(self.profile, "preferred_contract_types", []) else "B2B Contract")
        )

        return {
            "executive_hook": hook,
            "commercial_framing": {
                "proposed_rate_eur": rate,
                "contract_vehicle": vehicle,
                "recommended_term": "Flexible (Renewable contract or Permanent placement)",
                "estimated_monthly_value_eur": round(rate * 18.5, 0) if rate else round(self.profile.target_annual_salary_eur / 12, 0),
            },
            "discovery_attack_questions": [
                f"What is the single highest-priority strategic objective {company} needs this {title} role to solve in the next 90 days?",
                f"What are the existing friction points or operational dependencies that have delayed progress on this initiative so far?",
                f"What would constitute an undeniable win in the first quarter of this engagement?",
            ],
            "candidate_highlights": self.profile.flagship_achievements[:3],
        }
