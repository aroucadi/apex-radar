"""Deterministic rule-based evaluator for offline or fallback scoring."""

import hashlib
import re
from src.config import settings
from src.evaluator.candidate_profile import CANDIDATE_PROFILE, TARGET_PERSONAS
from src.models.lead import ContractLead
from src.models.evaluation import MatchEvaluation


class RuleBasedEvaluator:
    """Evaluates contract leads deterministically based on weighted profile matching."""

    HIGH_WEIGHT_KEYWORDS = {
        "mcp": 30,
        "model context protocol": 30,
        "agentic": 25,
        "ai delivery": 25,
        "delivery lead": 20,
        "sdlc": 20,
        "jira": 18,
        "less": 18,
        "safe": 16,
        "agile coach": 16,
        "flow metrics": 15,
        "alignify": 15,
        "developer productivity": 15,
    }

    MED_WEIGHT_KEYWORDS = {
        "genai": 12,
        "llm": 12,
        "banking": 12,
        "fintech": 10,
        "microservices": 10,
        "clean architecture": 10,
        "prompt engineering": 10,
        "pi planning": 10,
        "scrum of scrums": 8,
        "ci/cd": 8,
        "tdd": 8,
        "bdd": 8,
        "aws": 8,
    }

    def evaluate(self, lead: ContractLead) -> MatchEvaluation:
        text = f"{lead.title} {lead.full_description}".lower()

        matched_high = [kw for kw in self.HIGH_WEIGHT_KEYWORDS if re.search(r"\b" + re.escape(kw) + r"\b", text)]
        matched_med = [kw for kw in self.MED_WEIGHT_KEYWORDS if re.search(r"\b" + re.escape(kw) + r"\b", text)]

        raw_score = 30  # Baseline for passing strict contract + remote gates
        for kw in matched_high:
            raw_score += self.HIGH_WEIGHT_KEYWORDS[kw]
        for kw in matched_med:
            raw_score += self.MED_WEIGHT_KEYWORDS[kw]

        # Bonus for title match
        title_lower = lead.title.lower()
        if any(term in title_lower for term in ["delivery lead", "ai delivery", "agile coach", "sdlc"]):
            raw_score += 15

        # Bonus for high-yield compensation (>= 700 EUR)
        if lead.compensation.is_high_yield:
            raw_score += 10

        fit_score = min(100, max(0, raw_score))

        # Tier assignment
        if fit_score >= settings.tier_a_threshold:
            tier = "Tier-A"
        elif fit_score >= settings.tier_b_threshold:
            tier = "Tier-B"
        else:
            tier = "Tier-C"

        # Persona identification
        best_persona = "AI Delivery Lead"
        max_matches = -1
        for persona_key, p_data in TARGET_PERSONAS.items():
            matches = sum(1 for kw in p_data["keywords"] if re.search(r"\b" + re.escape(kw) + r"\b", text))
            if matches > max_matches:
                max_matches = matches
                best_persona = p_data["title"]

        all_matched = [kw.upper() for kw in matched_high + matched_med]

        # Draft executive 2-sentence hook
        top_topics = ", ".join(all_matched[:2]) if all_matched else "scaled delivery and AI workflows"
        hook = (
            f"Noticed {lead.company} is scaling {top_topics} in a distributed setup. "
            f"Having architected agentic SDLC workflows in Jira/MCP cutting refinement cycle time by 40% in enterprise banking, "
            f"I help technical teams establish predictable delivery flow from day one."
        )

        eval_id = f"eval_{hashlib.sha256(lead.posting_id.encode('utf-8')).hexdigest()[:16]}"

        return MatchEvaluation(
            evaluation_id=eval_id,
            posting_id=lead.posting_id,
            fit_score=fit_score,
            tier=tier,
            target_persona=best_persona,
            matched_strengths=all_matched[:5],
            concerns_or_gaps=[],
            outreach_hook=hook,
            evaluator_model="rule-fallback",
        )
