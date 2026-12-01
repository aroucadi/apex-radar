"""Unit tests for Universal Autonomous Market Scout & Self-Evolving Regional Discovery."""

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


def test_market_registry_brazil_and_taiwan_knowledge(tmp_path: Path):
    reg_file = tmp_path / "test_market_reg.json"
    reg = MarketKnowledgeRegistry(registry_path=reg_file)
    
    br = reg.get_market("brazil")
    assert br is not None
    assert br["currency"] == "BRL"
    assert br["eur_rate"] == 0.16
    assert any("LGPD" in a for a in br["regulatory_anchors"])
    
    tw = reg.get_market("taiwan")
    assert tw is not None
    assert tw["currency"] == "TWD"
    assert tw["eur_rate"] == 0.029
    assert "104.com.tw" in tw["portals"]


def test_sgd_compensation_normalization():
    norm = CompensationNormalizer()
    comp = norm.extract_and_normalize("Fractional CISO Mandate: S$ 1'600 / day in Singapore")
    assert comp.currency == "SGD"
    assert comp.min_amount == 1600.0
    assert comp.daily_rate_eur == 1120.0  # 1600 * 0.70
    assert comp.is_high_yield is True  # 1120 >= 700


def test_brazil_compensation_normalization():
    norm = CompensationNormalizer()
    comp = norm.extract_and_normalize("Consultoria PJ - Valor: R$ 4.500 / dia em Rio de Janeiro")
    assert comp.currency == "BRL"
    assert comp.min_amount == 4500.0
    assert comp.daily_rate_eur == 720.0  # 4500 * 0.16
    assert comp.is_high_yield is True  # 720 >= 700


def test_taiwan_compensation_normalization():
    norm = CompensationNormalizer()
    comp = norm.extract_and_normalize("Contract Modality: B2B Rate: NT$ 25,000 / day in Hsinchu")
    assert comp.currency == "TWD"
    assert comp.min_amount == 25000.0
    assert comp.daily_rate_eur == 725.0  # 25000 * 0.029
    assert comp.is_high_yield is True


def test_dynamic_currency_runtime_registration():
    norm = CompensationNormalizer()
    norm.register_currency(code="ZAR", symbols=["r", "rand", "zar"], eur_rate=0.05)
    comp = norm.extract_and_normalize("Rate: R 18,000 / day in Johannesburg")
    assert comp.currency == "ZAR"
    assert comp.daily_rate_eur == 900.0  # 18000 * 0.05
    assert comp.is_high_yield is True


def test_brazil_mamadiu_ba_autonomous_scout_and_scoring(tmp_path: Path):
    """Verify Mamadiu Ba in Rio Brazil triggers autonomous discovery, BRL normalization, and LGPD scoring."""
    db_file = tmp_path / "test_scout_brazil.db"
    db = Database(db_path=db_file)
    scout = AutonomousMarketScout(db=db)

    demos = CVParser.get_demo_profiles()
    mamadiu = demos["mamadiu-ba"]

    # 1. Run Universal Autonomous Scout for Mamadiu Ba
    result = scout.detect_and_scout_gaps(mamadiu)
    assert result["gap_detected"] is True
    assert result["region_scouted"] == "brazil"
    assert result["mandates_discovered"] >= 3

    # 2. Verify leads were ingested with Brazil metadata and BRL currency
    br_leads = db.get_leads(region="brazil", limit=10)
    assert len(br_leads) >= 3
    lead = br_leads[0]
    assert lead.get("region") == "brazil"
    assert lead.get("currency") == "BRL"
    assert (lead.get("daily_rate_eur") or 0.0) > 400.0

    # 3. Dynamic scoring evaluates Mamadiu Ba against IT Audit / SOX
    scorer = DynamicScorer(profile=mamadiu)
    eval_res = scorer.evaluate_lead(lead)
    assert eval_res.fit_score >= 80
    assert eval_res.tier in ["Tier-A", "Tier-B"]

    # 4. Strike proposal cites candidate's real SOX/ITGC achievements
    pitch = StrikeProposalGenerator.generate_pitch_pack(lead, profile=mamadiu)
    assert "inmail_hook" in pitch
    assert "b2b_proposal" in pitch
    assert "Itaú" in pitch["b2b_proposal"] or "SOX" in pitch["b2b_proposal"] or "LGPD" in pitch["b2b_proposal"]


def test_taiwan_mei_ling_chen_autonomous_scout_and_scoring(tmp_path: Path):
    """Verify Mei-Ling Chen in Taiwan triggers autonomous discovery, TWD normalization, and firmware scoring."""
    db_file = tmp_path / "test_scout_taiwan.db"
    db = Database(db_path=db_file)
    scout = AutonomousMarketScout(db=db)

    demos = CVParser.get_demo_profiles()
    mei_ling = demos["mei-ling-chen"]

    # 1. Run Universal Autonomous Scout for Mei-Ling Chen
    result = scout.detect_and_scout_gaps(mei_ling)
    assert result["gap_detected"] is True
    assert result["region_scouted"] == "taiwan"
    assert result["mandates_discovered"] >= 3

    # 2. Verify leads were ingested with Taiwan metadata and TWD currency
    tw_leads = db.get_leads(region="taiwan", limit=10)
    assert len(tw_leads) >= 3
    lead = tw_leads[0]
    assert lead.get("region") == "taiwan"
    assert lead.get("currency") == "TWD"
    assert (lead.get("daily_rate_eur") or 0.0) > 400.0

    # 3. Dynamic scoring matches semiconductor firmware profile
    scorer = DynamicScorer(profile=mei_ling)
    eval_res = scorer.evaluate_lead(lead)
    assert eval_res.fit_score >= 80
    assert eval_res.tier in ["Tier-A", "Tier-B"]
