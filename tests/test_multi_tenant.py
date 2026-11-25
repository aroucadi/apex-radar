"""Tests for Multi-Tenant Candidate Portals, Dynamic DNA Parsing, and Workplace Scorer."""

import pytest
from fastapi.testclient import TestClient

from src.evaluator.cv_parser import CVParser
from src.evaluator.dynamic_scorer import DynamicScorer
from src.models.lead import Compensation, ContractLead
from src.models.user_profile import TargetPersona, UserProfile
from src.storage.database import Database
from src.ui.app import app


@pytest.fixture
def test_db(tmp_path):
    """Isolated temporary SQLite database for multi-tenant testing."""
    db_file = tmp_path / "test_multi_tenant.db"
    return Database(db_path=db_file)


def test_demo_profiles_exist():
    """Verify built-in diverse demo archetypes (AI Delivery, Internal Audit & Risk, Fractional VP Eng)."""
    demos = CVParser.get_demo_profiles()
    assert "alaa-roucadi" in demos
    assert "sophie-mercier" in demos
    assert "marcus-thorne" in demos

    sophie = demos["sophie-mercier"]
    assert sophie.target_industry == "Finance & Audit"
    assert "onsite" in sophie.preferred_workplace
    assert "hybrid" in sophie.preferred_workplace
    assert "Internal Audit" in sophie.core_competencies

    marcus = demos["marcus-thorne"]
    assert marcus.target_industry == "Engineering & Cloud"
    assert "contract" in marcus.preferred_contract_types


def test_cv_parser_audit_extraction():
    """Test deterministic fallback parser extracts audit and governance profile accurately."""
    parser = CVParser(api_key=None)  # Force deterministic heuristic
    audit_cv = """
    Elena Rostova
    Senior Director of Internal Audit & Risk Compliance
    Geneva, Switzerland
    15+ years experience in Big 4 and Swiss private banking.
    Expertise in SOX, Internal Audit, IFRS, Risk Assessment, Corporate Governance, Internal Controls, AML, KYC.
    Led FINMA compliance readiness audit for tier-1 asset manager.
    Prefer hybrid or onsite contracts in Switzerland.
    Day rate expectation: 1200 CHF / day.
    """
    profile = parser.parse_profile(audit_cv, user_id="elena-audit")
    assert profile.user_id == "elena-audit"
    assert "Audit" in profile.headline or "Risk" in profile.headline
    assert profile.target_industry == "Finance & Audit"
    assert "Internal Audit" in profile.core_competencies or "SOX" in profile.core_competencies
    assert "onsite" in profile.preferred_workplace or "hybrid" in profile.preferred_workplace


def test_dynamic_scorer_differentiation():
    """Verify that different candidate DNAs receive distinct scores on the same mandate."""
    demos = CVParser.get_demo_profiles()
    alaa = demos["alaa-roucadi"]
    sophie = demos["sophie-mercier"]

    alaa_scorer = DynamicScorer(alaa)
    sophie_scorer = DynamicScorer(sophie)

    # 1. Audit Mandate in Geneva (Onsite/Hybrid)
    from datetime import datetime, timezone
    audit_lead = ContractLead(
        posting_id="lead_audit_geneva_01",
        source_platform="swiss_banking_board",
        external_id="ext_audit_01",
        title="Interim Head of Internal Audit & SOX Compliance",
        company="Banque Privée Genève",
        region="switzerland",
        location_city="Geneva",
        workplace_type="hybrid",
        is_remote=False,
        contract_type="contract",
        industry_domain="Finance & Audit",
        compensation=Compensation(daily_rate_eur=1150.0, is_high_yield=True),
        published_date=datetime.now(timezone.utc),
        url="https://example.com/audit",
        full_description="Lead the annual internal audit review, SOX testing, and FINMA regulatory alignment.",
        skills_detected=["Internal Audit", "SOX", "Internal Controls", "IFRS"],
    )

    eval_sophie = sophie_scorer.evaluate_lead(audit_lead)
    eval_alaa = alaa_scorer.evaluate_lead(audit_lead)

    # Sophie (Auditor, Geneva, Hybrid) should score significantly higher than Alaa on audit
    assert eval_sophie.fit_score > eval_alaa.fit_score
    assert eval_sophie.tier in ["Tier-A", "Tier-B"]
    assert "Internal Audit" in eval_sophie.matched_strengths or "SOX" in eval_sophie.matched_strengths

    # 2. AI SDLC Delivery Mandate (Remote)
    ai_lead = ContractLead(
        posting_id="lead_ai_delivery_02",
        source_platform="remote_radar",
        external_id="ext_ai_02",
        title="AI SDLC Delivery Lead & MCP Architect",
        company="Fintech Scaleup",
        region="europe_uk",
        workplace_type="remote",
        is_remote=True,
        contract_type="contract",
        industry_domain="AI & Data",
        compensation=Compensation(daily_rate_eur=850.0, is_high_yield=True),
        published_date=datetime.now(timezone.utc),
        url="https://example.com/ai",
        full_description="Drive scaled agile transformation using GenAI MCP agents and automated CI/CD pipelines.",
        skills_detected=["AI", "MCP", "Agile", "Delivery Lead", "CI/CD"],
    )

    eval_sophie_ai = sophie_scorer.evaluate_lead(ai_lead)
    eval_alaa_ai = alaa_scorer.evaluate_lead(ai_lead)

    # Alaa (AI Lead, Remote) should score significantly higher than Sophie on AI delivery
    assert eval_alaa_ai.fit_score > eval_sophie_ai.fit_score
    assert eval_alaa_ai.tier == "Tier-A"


def test_storage_tenant_isolation(test_db):
    """Verify tenant isolation for profiles, interactions, and telemetry."""
    demos = CVParser.get_demo_profiles()
    sophie = demos["sophie-mercier"]
    marcus = demos["marcus-thorne"]

    test_db.save_user_profile(sophie)
    test_db.save_user_profile(marcus)

    # Load back
    loaded_sophie = test_db.get_user_profile(sophie.user_id)
    assert loaded_sophie is not None
    assert loaded_sophie.name == sophie.name
    assert loaded_sophie.target_industry == "Finance & Audit"
    assert "hybrid" in loaded_sophie.preferred_workplace

    # Test distinct interaction statuses on same posting
    test_db.update_user_lead_status(sophie.user_id, "post_100", "shortlisted")
    test_db.update_user_lead_status(marcus.user_id, "post_100", "archived")

    with test_db._get_connection() as conn:
        r1 = conn.execute("SELECT status FROM user_lead_interactions WHERE user_id=? AND posting_id=?", (sophie.user_id, "post_100")).fetchone()
        r2 = conn.execute("SELECT status FROM user_lead_interactions WHERE user_id=? AND posting_id=?", (marcus.user_id, "post_100")).fetchone()
        assert r1["status"] == "shortlisted"
        assert r2["status"] == "archived"


def test_api_multi_tenant_routes():
    """Test FastAPI multi-tenant endpoints via TestClient."""
    client = TestClient(app)

    # 1. Dashboard loads with specific user_id
    res_sophie = client.get("/?user_id=sophie-mercier")
    assert res_sophie.status_code == 200
    assert "Sophie Mercier" in res_sophie.text

    # 2. List Demos API
    res_demos = client.get("/api/profile/demos")
    assert res_demos.status_code == 200
    data = res_demos.json()
    assert "sophie-mercier" in data
    assert "marcus-thorne" in data

    # 3. Upload Profile API
    res_upload = client.get("/api/profile/sophie-mercier")
    assert res_upload.status_code == 200
    pdata = res_upload.json()
    assert pdata["name"] == "Sophie Mercier"

    # 4. Calibrate Profile API
    cal_payload = {
        "user_id": "sophie-mercier",
        "target_day_rate_eur": 1250.0,
        "preferred_workplace": ["onsite", "hybrid"],
        "target_industry": "Finance & Audit",
    }
    res_cal = client.post("/api/profile/calibrate", json=cal_payload)
    assert res_cal.status_code == 200
    assert res_cal.json()["profile"]["target_day_rate_eur"] == 1250.0

    # 5. Leads endpoint with tenant user_id
    res_leads = client.get("/api/workspace/sophie-mercier/leads")
    assert res_leads.status_code == 200
    assert "leads" in res_leads.json()


def test_dynamic_ui_rendering_and_personas_for_non_tech_candidates():
    """Verify that when a non-tech candidate (Sophie Mercier - Audit Director) views the dashboard,
    the cockpit dynamically renders her real personas, achievements, and audit pedigree without hardcoded tech tiles."""
    client = TestClient(app)

    res = client.get("/?user_id=sophie-mercier")
    assert res.status_code == 200
    html = res.text

    # 1. Candidate Identity & Subtitle
    assert "Sophie Mercier" in html
    assert "Finance & Audit" in html

    # 2. Dynamic Tactical Alignment Cards
    # Should display her actual competencies and achievements, NOT "AI-Augmented SDLC"
    assert "Internal Audit" in html
    assert "SOX 404 Compliance" in html
    assert "UBS Wealth Management" in html or "PwC Switzerland" in html
    assert "CHF 450,000" in html or "FINMA" in html

    # 3. Dynamic Persona Lenses
    assert "Audit Director" in html

    # 4. Absence of Alaa's signature in Sophie's cockpit
    assert "alaaeddineroucadi@gmail.com" not in html


def test_dynamic_proposal_and_pitch_pack_generation():
    """Verify StrikeProposalGenerator dynamically tailors proposals, attack questions, and ROI to any candidate DNA."""
    from src.evaluator.proposal_generator import StrikeProposalGenerator

    demos = CVParser.get_demo_profiles()
    sophie = demos["sophie-mercier"]
    marcus = demos["marcus-thorne"]
    alaa = demos["alaa-roucadi"]

    lead = {
        "posting_id": "test_mandate_01",
        "title": "Head of Internal Controls & SOX",
        "company": "Nestlé Group",
        "daily_rate_eur": 1300.0,
        "matched_strengths": ["SOX 404 Compliance", "Internal Audit"],
    }

    # 1. Sophie Mercier (Finance & Audit)
    pack_sophie = StrikeProposalGenerator.generate_pitch_pack(lead, profile=sophie)
    assert "Sophie Mercier" in pack_sophie["b2b_proposal"]
    assert "Senior Internal Audit & Risk Governance Director" in pack_sophie["b2b_proposal"]
    assert "UBS Wealth Management" in pack_sophie["b2b_proposal"] or "FINMA" in pack_sophie["b2b_proposal"]
    assert any("audit" in q.lower() or "sox" in q.lower() or "control" in q.lower() for q in pack_sophie["killer_questions"])
    assert "external audit" in pack_sophie["rate_battlecard"]["roi_argument"].lower() or "regulatory" in pack_sophie["rate_battlecard"]["roi_argument"].lower()
    assert "mcp_sdlc" not in pack_sophie["lenses"]

    # 2. Marcus Thorne (Engineering & Cloud)
    pack_marcus = StrikeProposalGenerator.generate_pitch_pack(lead, profile=marcus)
    assert "Marcus Thorne" in pack_marcus["b2b_proposal"]
    assert "Fractional VP of Engineering" in pack_marcus["b2b_proposal"]
    assert any("cloud" in q.lower() or "architecture" in q.lower() for q in pack_marcus["killer_questions"])
    assert "cloud" in pack_marcus["rate_battlecard"]["roi_argument"].lower() or "engineering" in pack_marcus["rate_battlecard"]["roi_argument"].lower()

    # 3. Alaa Eddine Roucadi (AI & Scaled Agile - Preserved Backward Compatibility)
    pack_alaa = StrikeProposalGenerator.generate_pitch_pack(lead, profile=alaa)
    assert "Alaa Eddine Roucadi" in pack_alaa["b2b_proposal"]
    assert "mcp_sdlc" in pack_alaa["lenses"]
    assert "alignify_flow" in pack_alaa["lenses"]
    assert "safe_banking" in pack_alaa["lenses"]
