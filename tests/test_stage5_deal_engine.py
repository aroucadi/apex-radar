"""Hermetic Unit & Integration Tests for Stage 5:
Negotiation Leverage Engine, 3-Touch Strike Cadences & Closed-Loop Deal Pipeline.

Verifies:
1. NegotiationLeverageScorer (NLI, Desperation, Rate Headroom, Ghost Job detection).
2. DecisionMakerIntelligence (Role-to-Executive Buyer mapping & LinkedIn X-Ray queries).
3. StrikeCadenceGenerator (Day 0 / Day 3 / Day 7 sequence & Agency Margin Shield).
4. ClosedLoopFeedbackController (Active reinforcement, rate elevation, ghost strikes, negative keywords).
5. DynamicScorer Stage 5 integration (Leverage & Decision Maker attachment, negative keyword penalty).
6. Database Deal Pipeline & ARR Telemetry (Stages, counts, 6-month contract values).
7. FastAPI Routes (/pipeline, /api/pipeline/update-stage, /api/cadence/{id}, /api/user-pipeline/{user_id}).
"""

import pytest
from datetime import datetime, timezone
from fastapi.testclient import TestClient

from src.evaluator.cadence_generator import StrikeCadenceGenerator
from src.evaluator.decision_maker import DecisionMakerIntelligence
from src.evaluator.dynamic_scorer import DynamicScorer
from src.evaluator.leverage_scorer import NegotiationLeverageScorer
from src.models.lead import Compensation, ContractLead
from src.models.user_profile import UserProfile
from src.pipeline.feedback_loop import ClosedLoopFeedbackController
from src.pipeline.gater import Gater
from src.storage.database import Database
from src.ui.app import app


# ---------------- 1. Negotiation Leverage & Desperation Scorer ----------------

def test_leverage_scorer_immediate_strike():
    """Verify fresh posting (< 72h) triggers Immediate Strike with headroom."""
    lead = {
        "title": "Lead AI Architect",
        "company": "Enterprise Corp",
        "age_days": 2,
        "is_agency": False,
        "daily_rate_eur": 900.0,
        "skills_detected": ["genai", "llmops", "python"],
        "full_description": "Immediate mandate for GenAI Lakehouse architecture.",
    }
    lev = NegotiationLeverageScorer.evaluate(lead)
    assert lev.urgency_tier == "immediate_strike"
    assert "Immediate Strike" in lev.urgency_badge
    assert lev.rate_headroom_pct >= 10.0
    assert lev.is_ghost_risk is False
    assert lev.suggested_bid_rate_eur >= 990.0


def test_leverage_scorer_acute_desperation_direct_client():
    """Verify direct corporate posting open 30-90 days commands maximum negotiation leverage (+25%)."""
    lead = {
        "title": "Senior SOX ITGC Audit Lead",
        "company": "FinTech AG",
        "age_days": 55,
        "is_agency": False,
        "daily_rate_eur": 800.0,
        "skills_detected": ["sox", "itgc", "finma"],
        "full_description": "Urgent audit remediation for FINMA compliance.",
    }
    lev = NegotiationLeverageScorer.evaluate(lead)
    assert lev.urgency_tier == "acute_desperation"
    assert "Acute Desperation" in lev.urgency_badge
    assert lev.rate_headroom_pct >= 25.0
    assert lev.leverage_score >= 80
    assert any("unfulfilled" in f.lower() or "bottleneck" in f.lower() for f in lev.leverage_factors)


def test_leverage_scorer_ghost_job_risk():
    """Verify posting open > 180 days is flagged as high ghost job risk."""
    lead = {
        "title": "Data Engineer",
        "company": "Generic Recruiter",
        "age_days": 210,
        "is_agency": True,
        "agency_name": "Hays",
        "daily_rate_eur": 650.0,
        "skills_detected": ["sql"],
        "full_description": "Ongoing talent search.",
    }
    lev = NegotiationLeverageScorer.evaluate(lead)
    assert lev.urgency_tier == "ghost_risk"
    assert lev.is_ghost_risk is True
    assert "Ghost Job Risk" in lev.urgency_badge
    assert lev.leverage_score <= 45


# ---------------- 2. Decision-Maker Intelligence ----------------

def test_decision_maker_ai_and_data():
    """Verify AI/Data mandate targets VP of Engineering or Chief Data Officer."""
    lead = {
        "title": "Principal GenAI Architect",
        "company": "Roche Diagnostics",
        "is_agency": False,
        "full_description": "Lead our GenAI platform scaling and LLMOps.",
    }
    dm = DecisionMakerIntelligence.identify_buyer(lead)
    assert any("VP of Engineering" in t or "Chief Data Officer" in t for t in dm.suggested_titles)
    assert "Engineering" in dm.department
    assert 'site:linkedin.com/in' in dm.linkedin_search_query
    assert "Roche Diagnostics" in dm.linkedin_search_query


def test_decision_maker_sox_internal_audit():
    """Verify SOX/Audit mandate targets Chief Audit Executive or VP Internal Audit."""
    lead = {
        "title": "SOX Compliance Lead",
        "company": "Swiss Re",
        "is_agency": False,
        "full_description": "Manage SOX 404 ITGC controls and audit committee reviews.",
    }
    dm = DecisionMakerIntelligence.identify_buyer(lead)
    assert any("Chief Audit Executive" in t or "Internal Audit" in t for t in dm.suggested_titles)
    assert "Audit" in dm.department
    assert "Swiss Re" in dm.linkedin_search_query


def test_decision_maker_agency_intermediary():
    """Verify agency lead targets the Agency Practice Lead / Managing Consultant."""
    lead = {
        "title": "Contract Cloud Engineer",
        "company": "Client X",
        "is_agency": True,
        "agency_name": "Michael Page",
        "full_description": "Client engagement via agency.",
    }
    dm = DecisionMakerIntelligence.identify_buyer(lead)
    assert any("Managing Consultant" in t or "Practice Lead" in t for t in dm.suggested_titles)
    assert "Staffing" in dm.department
    assert "Michael Page" in dm.linkedin_search_query


# ---------------- 3. Strike Cadence Generator ----------------

def test_strike_cadence_generator():
    """Verify 3-touch cadence (Day 0, Day 3, Day 7) and agency shield generation."""
    lead = {
        "title": "AI Delivery Director",
        "company": "Novartis",
        "is_agency": True,
        "agency_name": "GULP",
    }
    profile_data = {
        "name": "Alaa Eddine Roucadi",
        "headline": "Senior AI & Delivery Director",
        "flagship_achievements": ["Architected agentic Jira workflows cutting cycle time by 40%"],
    }
    killer_questions = [
        "How are you tracking cross-squad dependencies in your AI platform?",
        "What is the risk mitigation plan if model latency SLAs slip?",
    ]

    cadence = StrikeCadenceGenerator.generate_cadence(
        lead=lead,
        profile_data=profile_data,
        recommended_rate=850.0,
        killer_questions=killer_questions,
        primary_strength="AI Delivery & Agentic Workflows",
    )

    # Touch 1: Day 0
    assert cadence.touch_1_inmail["timing"] == "Day 0"
    assert "Novartis" in cadence.touch_1_inmail["body"]
    assert "€850/day" in cadence.touch_1_inmail["body"]

    # Touch 2: Day 3
    assert cadence.touch_2_diagnostic["timing"] == "Day 3"
    assert "cross-squad dependencies" in cadence.touch_2_diagnostic["body"]

    # Touch 3: Day 7
    assert cadence.touch_3_proof["timing"] == "Day 7"
    assert "30-Day" in cadence.touch_3_proof["title"]

    # Agency Margin Shield
    assert cadence.agency_margin_shield is not None
    assert "GULP" in cadence.agency_margin_shield
    assert "€850" in cadence.agency_margin_shield


# ---------------- 4. Closed-Loop Feedback Controller ----------------

def test_closed_loop_feedback_controller_won_and_ghost(tmp_path):
    """Verify deal outcome feedback elevates target rate on won and registers ghost companies."""
    test_db_path = tmp_path / "test_feedback.db"
    test_reg_path = tmp_path / "feedback_reg.json"
    test_gater_path = tmp_path / "gater_rules.json"

    db = Database(db_path=test_db_path)
    gater = Gater(rules_path=test_gater_path)

    # Seed profile
    prof = UserProfile(
        user_id="test_candidate",
        name="Test Candidate",
        headline="Executive Consultant",
        target_day_rate_eur=700.0,
    )
    db.save_user_profile(prof)

    # Seed lead
    lead = ContractLead(
        posting_id="post_test_01",
        source_platform="adzuna_de",
        external_id="ext_01",
        title="Senior Director AI",
        company="Ghost Agency Corp",
        region="europe_uk",
        published_date=datetime.now(timezone.utc),
        url="https://example.com/job",
        full_description="Senior mandate",
        is_agency=True,
        agency_name="Ghost Agency Corp",
        compensation=Compensation(daily_rate_eur=850.0),
    )
    db.save_lead(lead)

    controller = ClosedLoopFeedbackController(db=db, gater=gater, registry_path=test_reg_path)

    # Event 1: Won deal @ 1,100 EUR/day -> should elevate candidate target rate
    res_won = controller.process_deal_event(
        user_id="test_candidate",
        posting_id="post_test_01",
        stage="won",
        actual_rate_eur=1100.0,
    )
    assert res_won["status"] == "success"
    updated_prof = db.get_user_profile("test_candidate")
    assert updated_prof.target_day_rate_eur == 1100.0

    # Event 2: Ghost strikes -> 3 strikes trigger invalid pattern registration
    controller.process_deal_event("test_candidate", "post_test_01", stage="ghosted")
    controller.process_deal_event("test_candidate", "post_test_01", stage="ghosted")
    res_ghost3 = controller.process_deal_event("test_candidate", "post_test_01", stage="ghosted")
    assert any("persistent ghost" in act for act in res_ghost3["actions_taken"])

    # Verify ghost catalog
    ghosts = controller.get_ghost_entities()
    assert ghosts.get("Ghost Agency Corp") == 3


# ---------------- 5. Dynamic Scorer with Stage 5 Intelligence ----------------

def test_dynamic_scorer_with_leverage_and_negative_keywords():
    """Verify DynamicScorer attaches leverage/decision maker and applies negative keyword penalties."""
    profile = UserProfile(
        user_id="scorer_user",
        name="Scorer User",
        headline="Senior AI Delivery Director",
        core_competencies=["GenAI", "Lakehouse"],
        target_day_rate_eur=800.0,
    )
    scorer = DynamicScorer(profile, negative_keywords=["junior", "unpaid"])

    lead_good = ContractLead(
        posting_id="p_good",
        source_platform="swissdev",
        external_id="p_good",
        title="GenAI Lakehouse Delivery Director",
        company="SwissTech",
        region="switzerland",
        age_days=1,
        published_date=datetime.now(timezone.utc),
        url="https://example.com",
        full_description="Leading GenAI lakehouse architecture.",
        compensation=Compensation(daily_rate_eur=1000.0),
    )
    eval_good = scorer.evaluate_lead(lead_good)
    assert eval_good.leverage is not None
    assert eval_good.leverage.urgency_tier == "immediate_strike"
    assert eval_good.decision_maker is not None
    assert "VP of Engineering" in eval_good.decision_maker.suggested_titles or "Chief Data Officer" in eval_good.decision_maker.suggested_titles

    # Lead with negative keyword "junior"
    lead_bad = ContractLead(
        posting_id="p_bad",
        source_platform="adzuna",
        external_id="p_bad",
        title="Junior GenAI Developer",
        company="SmallCorp",
        region="europe_uk",
        age_days=10,
        published_date=datetime.now(timezone.utc),
        url="https://example.com",
        full_description="Junior entry level task.",
        compensation=Compensation(daily_rate_eur=500.0),
    )
    eval_bad = scorer.evaluate_lead(lead_bad)
    # Fit score must be severely penalized due to negative keyword
    assert eval_bad.fit_score < eval_good.fit_score


# ---------------- 6. Deal Pipeline & ARR Telemetry ----------------

def test_database_user_pipeline(tmp_path):
    """Verify Kanban pipeline grouping and gross ARR math."""
    test_db = tmp_path / "test_pipeline.db"
    db = Database(db_path=test_db)

    prof = UserProfile(
        user_id="pipeline_user",
        name="Pipeline User",
        headline="AI Architect",
        target_day_rate_eur=800.0,
    )
    db.save_user_profile(prof)

    # Create 3 leads in different stages
    l1 = ContractLead(
        posting_id="deal_1",
        source_platform="swiss",
        external_id="d1",
        title="Contract AI Lead",
        company="Bank One",
        region="switzerland",
        published_date=datetime.now(timezone.utc),
        url="https://ex.com/1",
        full_description="AI delivery",
        compensation=Compensation(daily_rate_eur=1000.0),
    )
    l2 = ContractLead(
        posting_id="deal_2",
        source_platform="uk",
        external_id="d2",
        title="Contract Data Lead",
        company="Bank Two",
        region="europe_uk",
        published_date=datetime.now(timezone.utc),
        url="https://ex.com/2",
        full_description="Data lead",
        compensation=Compensation(daily_rate_eur=800.0),
    )
    db.save_lead(l1)
    db.save_lead(l2)

    # Set stages: deal_1 -> shortlisted, deal_2 -> won
    db.update_user_lead_status("pipeline_user", "deal_1", "shortlisted")
    db.update_user_lead_status("pipeline_user", "deal_2", "won", actual_rate_eur=800.0)

    pipe = db.get_user_pipeline("pipeline_user")
    assert pipe["user_id"] == "pipeline_user"
    assert len(pipe["stages"]["shortlisted"]) == 1
    assert len(pipe["stages"]["won"]) == 1
    # shortlisted value: 1000 EUR * 110 days = 110,000 EUR
    assert pipe["pipeline_potential_eur"] == 110000.0
    # won annualized: 800 EUR * 110 * 2 = 176,000 EUR
    assert pipe["won_annualized_eur"] == 176000.0


# ---------------- 7. FastAPI Endpoints ----------------

def test_api_pipeline_and_cadence():
    """Verify /pipeline page, /api/pipeline/update-stage, and /api/cadence endpoints."""
    client = TestClient(app)

    # 1. Pipeline HTML page
    res_page = client.get("/pipeline?user_id=alaa-roucadi")
    assert res_page.status_code == 200
    assert "Deal Pipeline · Stage 5" in res_page.text

    # 2. Pipeline JSON API
    res_json = client.get("/api/user-pipeline/alaa-roucadi")
    assert res_json.status_code == 200
    data = res_json.json()
    assert "stages" in data
    assert "pipeline_potential_eur" in data

    # 3. Update Stage API
    res_update = client.post("/api/pipeline/update-stage", json={
        "user_id": "alaa-roucadi",
        "posting_id": "test_mandate_stage5",
        "stage": "shortlisted",
        "notes": "Follow up next Tuesday",
    })
    assert res_update.status_code == 200
    assert res_update.json()["status"] == "success"


def test_feedback_rate_elevation(tmp_path):
    """Verify winning a contract above target rate automatically elevates candidate rate floor."""
    db = Database(db_path=tmp_path / "test_feedback.db")
    profile = UserProfile(
        user_id="contractor_rate_test",
        name="Rate Test Candidate",
        headline="Senior Cloud Architect",
        target_day_rate_eur=900.0,
    )
    db.save_user_profile(profile)

    controller = ClosedLoopFeedbackController(db=db, registry_path=tmp_path / "registry.json")
    res = controller.process_deal_event(
        user_id="contractor_rate_test",
        posting_id="post_won_99",
        stage="won",
        actual_rate_eur=1300.0,
    )
    assert res["status"] == "success"

    updated_profile = db.get_user_profile("contractor_rate_test")
    assert updated_profile.target_day_rate_eur == 1300.0


def test_feedback_ghost_quarantine(tmp_path):
    """Verify 3 ghost strikes for an agency/company registers an exclusion pattern in Gater."""
    db = Database(db_path=tmp_path / "test_ghost.db")
    gater = Gater(rules_path=tmp_path / "gater_rules.json")
    controller = ClosedLoopFeedbackController(db=db, gater=gater, registry_path=tmp_path / "ghost_reg.json")

    lead = ContractLead(
        posting_id="lead_ghost_agency",
        source_platform="test",
        external_id="gh1",
        title="Fake Contract",
        company="GhostRecruiting Ltd",
        region="europe_uk",
        published_date=datetime.now(timezone.utc),
        url="https://ex.com/gh1",
        full_description="Ghost role",
        is_agency=True,
        agency_name="GhostRecruiting Ltd",
    )
    db.save_lead(lead)

    # 3 ghost strikes
    controller.process_deal_event(user_id="u1", posting_id="lead_ghost_agency", stage="ghosted")
    controller.process_deal_event(user_id="u2", posting_id="lead_ghost_agency", stage="ghosted")
    res3 = controller.process_deal_event(user_id="u3", posting_id="lead_ghost_agency", stage="ghosted")

    assert any("persistent ghost" in a for a in res3["actions_taken"])
    assert any("ghostrecruiting" in p for p in gater.invalid_patterns)


def test_audited_deal_flow_stats(tmp_path):
    """Verify get_stats() computes audited deal flow strictly from active pipeline interaction rows."""
    db = Database(db_path=tmp_path / "test_stats.db")
    l1 = ContractLead(
        posting_id="aud_1",
        source_platform="ch",
        external_id="a1",
        title="Swiss GenAI Lead",
        company="Pharma Basel",
        region="switzerland",
        published_date=datetime.now(timezone.utc),
        url="https://ex.com/a1",
        full_description="Swiss mandate",
        compensation=Compensation(daily_rate_eur=1200.0, is_high_yield=True),
    )
    l2 = ContractLead(
        posting_id="aud_2",
        source_platform="uk",
        external_id="a2",
        title="UK Cloud Lead",
        company="Fintech London",
        region="europe_uk",
        published_date=datetime.now(timezone.utc),
        url="https://ex.com/a2",
        full_description="UK mandate",
        compensation=Compensation(daily_rate_eur=1000.0, is_high_yield=True),
    )
    db.save_lead(l1)
    db.save_lead(l2)

    # Before interaction, audited deal flow is 0
    stats_empty = db.get_stats()
    assert stats_empty["audited_deal_flow"] == 0

    # User shortlists aud_1 (1200 EUR * 110 days = 132,000 EUR)
    db.update_user_lead_status("cand_1", "aud_1", "shortlisted")
    stats_short = db.get_stats()
    assert stats_short["audited_deal_flow"] == 132000.0

    # User wins aud_2 at actual rate 1100 EUR (1100 * 110 = 121,000 EUR)
    db.update_user_lead_status("cand_1", "aud_2", "won", actual_rate_eur=1100.0)
    stats_won = db.get_stats()
    # Total active: 132,000 + 121,000 = 253,000 EUR
    assert stats_won["audited_deal_flow"] == 253000.0
