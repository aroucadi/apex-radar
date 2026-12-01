"""Tests for semantic scoring and rule fallback evaluator."""

from datetime import datetime, timezone
from src.evaluator.rule_fallback import RuleBasedEvaluator
from src.evaluator.gemini_evaluator import GeminiEvaluator
from src.models.lead import Compensation, ContractLead


def test_rule_evaluator_swiss_priority_match():
    evaluator = RuleBasedEvaluator()
    lead = ContractLead(
        posting_id="lead_swiss_test",
        source_platform="swissdevjobs",
        external_id="ch_101",
        title="Senior Agile Coach & AI Delivery Lead (Mandat)",
        company="Swiss Financial Group",
        region="switzerland",
        is_remote=True,
        remote_scope="europe",
        is_contract=True,
        contract_type="contract",
        compensation=Compensation(
            raw_str="CHF 1'400 / jour",
            currency="CHF",
            min_amount=1400,
            max_amount=1400,
            daily_rate_eur=1484.0,
            is_high_yield=True,
        ),
        published_date=datetime.now(timezone.utc),
        age_days=1,
        url="https://swissdevjobs.ch/jobs/lead-agile-coach",
        full_description=(
            "Mandat de 12 mois basé à Genève / Zurich (100% Remote en Suisse). "
            "Accompagnement LeSS et déploiement de l'outillage GenAI pour les squads de delivery bancaire."
        ),
    )

    eval_result = evaluator.evaluate(lead)
    assert eval_result.fit_score >= 85
    assert eval_result.tier == "Tier-A"
    # Must include SwissCaution anchor in the tailored outreach hook
    assert "SwissCaution" in eval_result.outreach_hook
    assert "Switzerland" in eval_result.outreach_hook


def test_rule_evaluator_uk_outside_ir35_match():
    evaluator = RuleBasedEvaluator()
    lead = ContractLead(
        posting_id="lead_uk_tier_a_test",
        source_platform="jobicy_uk",
        external_id="uk_101",
        title="Technical Delivery Lead - Agentic SDLC & MCP",
        company="London AI FinTech",
        region="europe_uk",
        is_remote=True,
        remote_scope="emea",
        is_contract=True,
        contract_type="contract",
        compensation=Compensation(
            raw_str="£850/day Outside IR35",
            currency="GBP",
            min_amount=850,
            max_amount=850,
            daily_rate_eur=1003.0,
            is_high_yield=True,
        ),
        published_date=datetime.now(timezone.utc),
        age_days=1,
        url="https://example.com/uk-tier-a",
        full_description=(
            "We are seeking an enterprise Technical Delivery Lead to scale agentic AI workflows in Jira "
            "and deploy Model Context Protocol (MCP) integrations across our distributed feature squads. "
            "Operating Outside IR35."
        ),
    )

    eval_result = evaluator.evaluate(lead)
    assert eval_result.fit_score >= 85
    assert eval_result.tier == "Tier-A"
    assert "MCP" in [s.upper() for s in eval_result.matched_strengths]
    assert "Outside IR35" in eval_result.outreach_hook


def test_rule_evaluator_gcc_match():
    evaluator = RuleBasedEvaluator()
    lead = ContractLead(
        posting_id="lead_gcc_test",
        source_platform="jobicy_uae",
        external_id="uae_101",
        title="Head of Delivery & AI Operating Model",
        company="Dubai Tech Fund",
        region="gcc_mena",
        is_remote=True,
        remote_scope="emea",
        is_contract=True,
        contract_type="fractional",
        compensation=Compensation(
            raw_str="4,500 AED / day",
            currency="AED",
            min_amount=4500,
            daily_rate_eur=1125.0,
            is_high_yield=True,
        ),
        published_date=datetime.now(timezone.utc),
        age_days=0,
        url="https://example.com/gcc-mandate",
        full_description="Drive scaled delivery operating model and agile flow across Dubai and Riyadh tech entities.",
    )

    eval_result = evaluator.evaluate(lead)
    assert eval_result.fit_score >= 80
    assert "GCC" in eval_result.outreach_hook or "Dubai" in eval_result.outreach_hook


def test_rule_evaluator_low_match():
    evaluator = RuleBasedEvaluator()
    lead = ContractLead(
        posting_id="lead_low_match",
        source_platform="global_remote",
        external_id="102",
        title="Senior WordPress / PHP Developer",
        company="Marketing Agency",
        region="global",
        is_remote=True,
        remote_scope="worldwide",
        is_contract=True,
        contract_type="freelance",
        published_date=datetime.now(timezone.utc),
        age_days=2,
        url="https://example.com/low-match",
        full_description="Build custom WordPress templates and integrate WooCommerce plugins.",
    )

    eval_result = evaluator.evaluate(lead)
    assert eval_result.fit_score < 70
    assert eval_result.tier == "Tier-C"


def test_gemini_fallback_without_key():
    evaluator = GeminiEvaluator(api_key=None)
    lead = ContractLead(
        posting_id="fallback_test",
        source_platform="free_work_freelance",
        external_id="103",
        title="Agile Coach & AI Transformation Lead",
        company="Retail Enterprise",
        region="europe_uk",
        is_remote=True,
        remote_scope="europe",
        is_contract=True,
        contract_type="freelance",
        compensation=Compensation(
            raw_str="800 € / jour",
            currency="EUR",
            min_amount=800,
            daily_rate_eur=800.0,
            is_high_yield=True,
        ),
        published_date=datetime.now(timezone.utc),
        age_days=0,
        url="https://example.com/fallback",
        full_description="Accompagnement de tribus agiles et mise en place de flux de delivery avec l'IA.",
    )

    eval_result = evaluator.evaluate(lead)
    assert eval_result.evaluator_model == "rule-fallback"
    assert eval_result.fit_score >= 70
