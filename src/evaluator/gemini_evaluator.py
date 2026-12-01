"""Gemini 1.5 Flash LLM Evaluator with fallback to Rule-Based Evaluator."""

import hashlib
import json
import logging
from src.config import settings
from src.evaluator.candidate_profile import CANDIDATE_PROFILE
from src.evaluator.rule_fallback import RuleBasedEvaluator
from src.models.lead import ContractLead
from src.models.evaluation import MatchEvaluation

logger = logging.getLogger(__name__)


class GeminiEvaluator:
    """Evaluates contract leads using Google Gemini Flash API with structured JSON."""

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.gemini_api_key
        self.fallback = RuleBasedEvaluator()
        self.client = None

        if self.api_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Could not initialize Google GenAI Client: {e}. Will use rule fallback.")

    def evaluate(self, lead: ContractLead) -> MatchEvaluation:
        # If no client or API key, use deterministic fallback
        if not self.client:
            return self.fallback.evaluate(lead)

        prompt = f"""
You are an executive talent agent evaluating freelance and contract opportunities for {CANDIDATE_PROFILE['name']}.

### Candidate Profile:
- Headline: {CANDIDATE_PROFILE['headline']}
- Location: {CANDIDATE_PROFILE['location']}
- Strategic Priority Markets:
  1. Switzerland (P0): Top Priority Market (CHF rates). Anchor: SwissCaution (Nyon, Switzerland) enterprise LeSS & digital guarantee platform.
  2. United Kingdom (P1): High Priority Market (£ rates, Outside IR35). Anchor: Enterprise Banking & FinTech transformation.
  3. GCC & Middle East (P2): High Priority Market (AED/SAR rates). Anchor: Enterprise scaling, AI operating model enablement.
- Core Competencies: {", ".join(CANDIDATE_PROFILE['core_competencies'])}
- Flagship Achievements:
  - {CANDIDATE_PROFILE['flagship_achievements'][0]}
  - {CANDIDATE_PROFILE['flagship_achievements'][1]}
  - {CANDIDATE_PROFILE['flagship_achievements'][2]}
  - {CANDIDATE_PROFILE['flagship_achievements'][3]}

### Contract Lead to Evaluate:
- Title: {lead.title}
- Company: {lead.company}
- Region: {lead.region} (Remote Scope: {lead.remote_scope})
- Contract Type: {lead.contract_type}
- Stated Rate / Compensation: {lead.compensation.raw_str or 'Not disclosed'} (Daily EUR approx: {lead.compensation.daily_rate_eur or 'N/A'})
- Full Description:
{lead.full_description[:3000]}

### Strategic Weighting Instructions:
- SWITZERLAND BONUS: If the role is in Switzerland (CHF, Zurich, Geneva, Lausanne, Basel, Nyon, Swiss Remote), award strong positive weight (+10 to +15 pts) and mention Alaa's previous mandate at SwissCaution in Nyon.
- UK REMOTE BONUS: If the role is UK Remote or Outside IR35 (£ rates), award strong positive weight (+10 pts).
- GCC / MIDDLE EAST BONUS: If the role is UAE, Saudi Arabia, or Qatar (AED/SAR), award strong positive weight (+10 pts).

### Output Instructions:
Respond ONLY with a valid JSON object matching this exact schema:
{{
  "fit_score": <int between 0 and 100>,
  "tier": <"Tier-A" if fit_score >= 85 else "Tier-B" if fit_score >= 70 else "Tier-C">,
  "target_persona": <one of "AI Delivery Lead / GenAI Program Director", "AI-Augmented SDLC Architect / Developer Productivity Lead", "Enterprise Agile & Scaling Coach (FinTech / Banking)", "Fractional Head of Delivery (AI Scaleups)">,
  "matched_strengths": [<up to 4 concise bullet strings>],
  "concerns_or_gaps": [<concerns if any>],
  "outreach_hook": <a compelling 2-sentence executive outreach hook tailored to this specific company and problem>
}}
"""

        try:
            response = self.client.models.generate_content(
                model="gemini-1.5-flash",
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )
            data = json.loads(response.text)

            fit_score = int(data.get("fit_score", 50))
            if fit_score >= settings.tier_a_threshold:
                tier = "Tier-A"
            elif fit_score >= settings.tier_b_threshold:
                tier = "Tier-B"
            else:
                tier = "Tier-C"

            eval_id = f"eval_{hashlib.sha256(lead.posting_id.encode('utf-8')).hexdigest()[:16]}"

            return MatchEvaluation(
                evaluation_id=eval_id,
                posting_id=lead.posting_id,
                fit_score=fit_score,
                tier=tier,
                target_persona=data.get("target_persona", "AI Delivery Lead"),
                matched_strengths=data.get("matched_strengths", []),
                concerns_or_gaps=data.get("concerns_or_gaps", []),
                outreach_hook=data.get("outreach_hook", ""),
                evaluator_model="gemini-1.5-flash",
            )
        except Exception as e:
            logger.warning(f"Gemini evaluation failed ({e}). Falling back to rule-based evaluator.")
            return self.fallback.evaluate(lead)
