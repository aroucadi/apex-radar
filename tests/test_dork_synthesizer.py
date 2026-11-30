"""Unit tests for Candidate-Driven Search Dork Synthesizer."""

from src.evaluator.cv_parser import CVParser
from src.scout.dork_synthesizer import DorkSynthesizer


def test_dork_synthesizer_generates_multi_category_dorks():
    """Verify synthesis of ATS direct, enterprise B2B, and advisory dorks."""
    profiles = CVParser.get_demo_profiles()
    profile = profiles["alaa-roucadi"]

    dorks = DorkSynthesizer.synthesize_dorks_for_profile(profile, target_country="europe_uk")

    assert len(dorks) >= 3
    categories = {d.category for d in dorks}
    assert "ats_direct" in categories
    assert "enterprise_b2b" in categories
    assert "advisory_retained" in categories

    # Verify ATS dorks contain target domains
    ats_dorks = [d for d in dorks if d.category == "ats_direct"]
    assert any("boards.greenhouse.io" in d.query_string for d in ats_dorks)
    assert any("jobs.lever.co" in d.query_string for d in ats_dorks)

    # Verify Enterprise dorks contain negative exclusion filters
    ent_dorks = [d for d in dorks if d.category == "enterprise_b2b"]
    assert any("-intern" in d.query_string for d in ent_dorks)
    assert any("-junior" in d.query_string for d in ent_dorks)


def test_dork_synthesizer_localizes_for_brazil_pj():
    """Verify B2B contract dorks dynamically inject Brazilian PJ modalities."""
    profiles = CVParser.get_demo_profiles()
    profile = profiles["marcus-thorne"]

    dorks = DorkSynthesizer.synthesize_dorks_for_profile(profile, target_country="brazil")

    assert any(d.country == "Brazil" for d in dorks)
    # Check for PJ or pessoa jurídica keywords
    all_queries = " ".join(d.query_string.lower() for d in dorks)
    assert "pj" in all_queries or "pessoa jurídica" in all_queries


def test_dork_synthesizer_localizes_for_switzerland_tagessatz():
    """Verify B2B contract dorks dynamically inject Swiss day rate and contracting terms."""
    profiles = CVParser.get_demo_profiles()
    profile = profiles["sophie-mercier"]

    dorks = DorkSynthesizer.synthesize_dorks_for_profile(profile, target_country="switzerland")

    all_queries = " ".join(d.query_string.lower() for d in dorks)
    assert "switzerland" in all_queries
    assert any(term in all_queries for term in ["contract", "freelance", "tagessatz", "chf"])
