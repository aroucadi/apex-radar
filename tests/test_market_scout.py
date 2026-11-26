"""Unit tests for Autonomous Market Scout & Self-Evolving Regional Discovery."""

from pathlib import Path
from src.evaluator.cv_parser import CVParser
from src.evaluator.dynamic_scorer import DynamicScorer
from src.evaluator.proposal_generator import StrikeProposalGenerator
from src.pipeline.market_scout import AutonomousMarketScout, MarketKnowledgeRegistry
from src.pipeline.normalizer import CompensationNormalizer
from src.storage.database import Database


def test_market_registry_singapore_knowledge(tmp_path: Path):
    reg_file = tmp_path / "test_market_reg.json"
    reg = MarketKnowledgeRegistry(registry_path=reg_file)
    sg = reg.get_market("singapore")
    assert sg is not None
    assert sg["currency"] == "SGD"
    assert sg["eur_rate"] == 0.70
    assert "MAS TRM Guidelines" in sg["regulatory_anchors"]
    assert "nodeflair.com" in sg["portals"]


def test_sgd_compensation_normalization():
    norm = CompensationNormalizer()
    comp = norm.extract_and_normalize("Fractional CISO Mandate: S$ 1'600 / day in Singapore")
    assert comp.currency == "SGD"
    assert comp.min_amount == 1600.0
    assert comp.daily_rate_eur == 1120.0  # 1600 * 0.70
    assert comp.is_high_yield is True  # 1120 >= 700


def test_autonomous_scout_gap_detection_and_ingestion(tmp_path: Path):
    db_file = tmp_path / "test_scout.db"
    db = Database(db_path=db_file)
    scout = AutonomousMarketScout(db=db)

    demos = CVParser.get_demo_profiles()
    alex_tan = demos["alex-tan"]

    # Run Autonomous Scout
    result = scout.detect_and_scout_gaps(alex_tan)
    assert result["gap_detected"] is True
    assert result["region_scouted"] == "singapore"
    assert result["mandates_discovered"] >= 3

    # Verify leads were persisted in DB
    sg_leads = db.get_leads(region="singapore", limit=10)
    assert len(sg_leads) >= 3
    aspire = next(l for l in sg_leads if "Aspire" in l.get("company", ""))
    assert (aspire.get("daily_rate_eur") or 0.0) >= 1000.0

    # Verify dynamic scoring matches Alex Tan with MAS TRM / CISO
    scorer = DynamicScorer(profile=alex_tan)
    eval_res = scorer.evaluate_lead(aspire)
    assert eval_res.fit_score >= 80
    assert eval_res.tier in ["Tier-A", "Tier-B"]
    assert any("MAS" in s or "Zero Trust" in s or "CISO" in s for s in eval_res.matched_strengths)

    # Verify dynamic pitch pack generation
    pitch = StrikeProposalGenerator.generate_pitch_pack(aspire, profile=alex_tan)
    assert "inmail_hook" in pitch
    assert "b2b_proposal" in pitch
    assert "Aspire" in pitch["b2b_proposal"]
    assert pitch["rate_battlecard"]["recommended_rate_eur"] >= 1000.0
