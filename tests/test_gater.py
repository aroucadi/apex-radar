"""Tests for strict contract, remote, junior exclusion, and agency gating."""

from src.models.lead import RawPosting
from src.pipeline.gater import Gater


def test_contract_remote_valid():
    gater = Gater()
    posting = RawPosting(
        raw_id="raw_1",
        source_platform="free_work",
        external_id="1",
        title="Technical Delivery Lead (Freelance 100% Remote)",
        company="Fintech EU",
        location_raw="Europe",
        full_text="Mission freelance B2B de 6 mois. Télétravail total.",
    )
    result = gater.evaluate(posting)
    assert result.passed is True
    assert result.is_contract is True
    assert result.is_remote is True
    assert result.contract_type == "freelance"


def test_rejection_onsite():
    gater = Gater(strict_remote=True)
    posting = RawPosting(
        raw_id="raw_2",
        source_platform="generic",
        external_id="2",
        title="AI Engineer",
        company="Office Corp",
        location_raw="Frankfurt",
        full_text="Contract position, 100% on-site presence required at our Frankfurt headquarters.",
    )
    result = gater.evaluate(posting)
    assert result.passed is False
    assert "strict_onsite_or_heavy_hybrid" in result.rejection_reasons


def test_rejection_permanent_no_remote():
    gater = Gater(strict_remote=True, strict_contract=True)
    posting = RawPosting(
        raw_id="raw_3",
        source_platform="generic",
        external_id="3",
        title="Scrum Master (CDI)",
        company="Traditional Bank",
        location_raw="Paris",
        full_text="Poste en CDI à pourvoir immédiatement dans nos locaux.",
    )
    result = gater.evaluate(posting)
    assert result.passed is False
    assert "not_contract_or_freelance" in result.rejection_reasons
    assert "no_remote_indicator" in result.rejection_reasons


def test_universal_multitenant_classification():
    """Verify that multi-tenant gater classifies rather than drops non-remote audit mandates."""
    gater = Gater(strict_remote=False, strict_contract=False)
    posting = RawPosting(
        raw_id="raw_audit_1",
        source_platform="swiss_jobs",
        external_id="audit_1",
        title="Senior Internal Audit Director (Geneva)",
        company="Pictet & Cie",
        location_raw="Geneva, Switzerland",
        full_text="Permanent position based in Geneva. Review internal controls, SOX testing, and IFRS.",
    )
    result = gater.evaluate(posting)
    assert result.passed is True
    assert result.workplace_type == "onsite"
    assert result.contract_type == "permanent"
    assert result.industry_domain == "Finance & Audit"


def test_rejection_internship():
    gater = Gater()
    posting = RawPosting(
        raw_id="raw_4",
        source_platform="free_work",
        external_id="4",
        title="Stage / Alternance AI Delivery Assistant",
        company="Startup",
        location_raw="Remote",
        full_text="Stage de fin d'études rémunéré en télétravail.",
    )
    result = gater.evaluate(posting)
    assert result.passed is False
    assert "junior_or_internship_title" in result.rejection_reasons


def test_rejection_german_student_and_entry_programs():
    """Verify DACH-specific junior/student exclusions (Werkstudent, Duales Studium, Ausbildung)."""
    gater = Gater()

    postings = [
        RawPosting(
            raw_id="de_1",
            source_platform="freelancermap",
            external_id="de_1",
            title="Werkstudent (m/w/d) Data Science & Machine Learning",
            company="Munich AI GmbH",
            location_raw="Munich",
            full_text="Unterstützung unseres Teams bei Data Pipelines.",
        ),
        RawPosting(
            raw_id="de_2",
            source_platform="stepstone",
            external_id="de_2",
            title="Duales Studium Wirtschaftsinformatik (B.Sc.)",
            company="Enterprise AG",
            location_raw="Stuttgart",
            full_text="Praxisnahes Studium mit DHBW Kooperation.",
        ),
        RawPosting(
            raw_id="de_3",
            source_platform="indeed",
            external_id="de_3",
            title="Ausbildung Fachinformatiker Anwendungsentwicklung",
            company="Tech Corp",
            location_raw="Berlin",
            full_text="Beginne deine Ausbildung bei uns.",
        ),
        RawPosting(
            raw_id="de_4",
            source_platform="generic",
            external_id="de_4",
            title="Master Thesis / Abschlussarbeit GenAI Evaluation",
            company="Research Lab",
            location_raw="Zurich",
            full_text="Master student for thesis project.",
        ),
    ]

    for p in postings:
        res = gater.evaluate(p)
        assert res.passed is False, f"Failed to reject junior/student posting: {p.title}"
        assert "junior_or_internship_title" in res.rejection_reasons


def test_rejection_speculative_and_invalid_postings():
    """Verify filtering of speculative / talentpool entries from DACH-data-job-market."""
    gater = Gater()

    p_initiativ = RawPosting(
        raw_id="inv_1",
        source_platform="generic",
        external_id="inv_1",
        title="Initiativbewerbung für IT & Consulting",
        company="Global Consulting",
        location_raw="Remote",
        full_text="Keine passende Stelle gefunden? Bewirb dich initiativ.",
    )
    res1 = gater.evaluate(p_initiativ)
    assert res1.passed is False
    assert "speculative_or_invalid_posting" in res1.rejection_reasons

    p_talentpool = RawPosting(
        raw_id="inv_2",
        source_platform="generic",
        external_id="inv_2",
        title="Talentpool / Spontaneous Application - Cloud Engineers",
        company="Cloud Services",
        location_raw="Worldwide",
        full_text="Join our talent network for upcoming remote contracts.",
    )
    res2 = gater.evaluate(p_talentpool)
    assert res2.passed is False
    assert "speculative_or_invalid_posting" in res2.rejection_reasons


def test_agency_and_intermediary_detection():
    """Verify staffing agency detection across German and international firms."""
    gater = Gater()

    hays_posting = RawPosting(
        raw_id="ag_1",
        source_platform="freelancermap",
        external_id="ag_1",
        title="Senior Python Cloud Architect (Remote)",
        company="Hays Professional Solutions GmbH",
        location_raw="Remote DACH",
        full_text="Für unseren Endkunden suchen wir einen freiberuflichen Cloud Architekten.",
    )
    res_hays = gater.evaluate(hays_posting)
    assert res_hays.passed is True
    assert res_hays.is_agency is True
    assert res_hays.agency_name == "Hays"

    gulp_posting = RawPosting(
        raw_id="ag_2",
        source_platform="gulp",
        external_id="ag_2",
        title="Lead Data Engineer (Databricks)",
        company="GULP Information Services",
        location_raw="Frankfurt",
        full_text="Freelance Projekt für 12 Monate.",
    )
    res_gulp = gater.evaluate(gulp_posting)
    assert res_gulp.passed is True
    assert res_gulp.is_agency is True
    assert res_gulp.agency_name == "GULP"

    direct_posting = RawPosting(
        raw_id="dir_1",
        source_platform="swiss_direct",
        external_id="dir_1",
        title="Principal AI Delivery Architect",
        company="Roche Diagnostics",
        location_raw="Basel, Switzerland",
        full_text="Direct freelance contract with Roche Diagnostics.",
    )
    res_direct = gater.evaluate(direct_posting)
    assert res_direct.passed is True
    assert res_direct.is_agency is False
    assert res_direct.agency_name is None


def test_autonomous_dynamic_gater_rule_registration(tmp_path):
    """Verify self-evolving runtime pattern learning without code changes."""
    custom_rules = tmp_path / "custom_gater_rules.json"
    gater = Gater(rules_path=custom_rules)

    # 1. Dynamically learn a new regional junior title
    gater.register_junior_exclusion(r"\bbachelorand\b")
    p_bachelor = RawPosting(
        raw_id="dyn_1",
        source_platform="generic",
        external_id="dyn_1",
        title="Bachelorand Data Science",
        company="Corp",
        location_raw="Munich",
        full_text="Abschlussarbeit im Bereich LLM.",
    )
    res = gater.evaluate(p_bachelor)
    assert res.passed is False
    assert "junior_or_internship_title" in res.rejection_reasons

    # 2. Dynamically learn a new recruitment agency
    gater.register_agency_pattern(r"\bapex\s*staffing\b", "Apex Staffing")
    p_agency = RawPosting(
        raw_id="dyn_2",
        source_platform="generic",
        external_id="dyn_2",
        title="Contract Senior Security Architect",
        company="Apex Staffing Solutions Ltd",
        location_raw="Remote",
        full_text="Remote B2B contract opportunity.",
    )
    res_agency = gater.evaluate(p_agency)
    assert res_agency.passed is True
    assert res_agency.is_agency is True
    assert res_agency.agency_name == "Apex Staffing"
