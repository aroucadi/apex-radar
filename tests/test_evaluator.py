"""Tests for semantic scoring and rule fallback evaluator."""

from datetime import datetime, timezone
from src.evaluator.rule_fallback import RuleBasedEvaluator
from src.evaluator.gemini_evaluator import GeminiEvaluator
from src.models.lead import Compensation, ContractLead


def test_rule_evaluator_high_match():
    evaluator = RuleBasedEvaluator()
    lead = ContractLead(
        posting_id="lead_tier_a_test",
        source_platform="jobserve_uk",
        external_id="101",
        title="Technical Delivery Lead - Agentic SDLC & MCP",
        company="Global AI Bank",
        region="europe_uk",
        is_remote=True,
        remote_scope="emea",
        is_contract=True,
        contract_type="contract",
        compensation=Compensation(
            raw_str="£850/day",
            currency="GBP",
            min_amount=850,
            max_amount=850,
            daily_rate_eur=994.5,
            is_high_yield=True,
        ),
        published_date=datetime.now(timezone.utc),
        age_days=1,
        url="https://example.com/tier-a",
        full_description=(
            "We are seeking an enterprise Technical Delivery Lead to scale agentic AI workflows in Jira "
            "and deploy Model Context Protocol (MCP) integrations across our distributed feature squads. "
            "Experience with SAFe or LeSS in a regulated banking environment is strongly desired."
        ),
    )

    eval_result = evaluator.evaluate(lead)
    assert eval_result.fit_score >= 85
    assert eval_result.tier == "Tier-A"
    assert "MCP" in [s.upper() for s in eval_result.matched_strengths]
    assert len(eval_result.outreach_hook) > 20
    assert "Global AI Bank" in eval_result.outreach_hook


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
    # Without an API key, GeminiEvaluator should transparently use the rule-based fallback
    evaluator = GeminiEvaluator(api_key=None)
    lead = ContractLead(
        posting_id="fallback_test",
        source_platform="free_work",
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
