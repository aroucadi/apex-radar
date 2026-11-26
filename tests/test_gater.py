"""Tests for strict contract and remote gating."""

from datetime import datetime, timezone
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
