"""Unit tests for DACH Adzuna Multi-Country Connector."""

from datetime import datetime, timezone
from src.connectors.dach_adzuna import AdzunaConnector


def test_adzuna_offline_mock_postings():
    """Verify that AdzunaConnector produces high-fidelity DE, AT, and CH contractor listings in mock/offline mode."""
    connector = AdzunaConnector(app_id="", app_key="")
    postings = connector.fetch_postings()

    assert len(postings) >= 4

    platforms = [p.source_platform for p in postings]
    assert "adzuna_de" in platforms
    assert "adzuna_at" in platforms
    assert "adzuna_ch" in platforms

    # Verify Munich / BMW listing
    de_postings = [p for p in postings if p.source_platform == "adzuna_de"]
    assert any("Data Architect" in p.title for p in de_postings)
    assert any("BMW" in p.company for p in de_postings)

    # Verify Basel / Novartis listing
    ch_postings = [p for p in postings if p.source_platform == "adzuna_ch"]
    assert any("SOX" in p.title or "Audit" in p.title for p in ch_postings)


def test_parse_adzuna_api_payload():
    """Verify conversion of raw Adzuna JSON search result payload to RawPosting."""
    connector = AdzunaConnector()

    raw_payload = [
        {
            "id": "12345678",
            "title": "<strong>Lead</strong> Data Engineer (Contract / Freelance)",
            "company": {"display_name": "Hays Professional Solutions"},
            "location": {"display_name": "Frankfurt am Main, Germany"},
            "description": "Enterprise cloud project with <strong>PySpark</strong> and Snowflake. TJM 900 €.",
            "salary_min": 190000,
            "salary_max": 220000,
            "contract_type": "contract",
            "contract_time": "full_time",
            "redirect_url": "https://www.adzuna.de/land/ad/12345678",
            "created": datetime.now(timezone.utc).isoformat(),
        }
    ]

    postings = connector.parse_adzuna_results("de", raw_payload)
    assert len(postings) == 1

    p = postings[0]
    assert p.external_id == "12345678"
    assert p.source_platform == "adzuna_de"
    assert p.title == "Lead Data Engineer (Contract / Freelance)"
    assert p.company == "Hays Professional Solutions"
    assert p.location_raw == "Frankfurt am Main, Germany"
    assert "Compensation: EUR 190,000 - 220,000" in p.full_text
    assert p.raw_url == "https://www.adzuna.de/land/ad/12345678"


def test_adzuna_autonomous_country_and_role_expansion():
    """Verify dynamic runtime expansion of target countries and queries."""
    connector = AdzunaConnector()

    assert "de" in connector.countries
    assert "sg" not in connector.countries

    # Expand to Singapore and UK
    connector.add_target_country("sg")
    connector.add_target_country("gb")

    assert "sg" in connector.countries
    assert "gb" in connector.countries

    # Expand search roles
    connector.add_search_role("fractional ciso")
    assert "fractional ciso" in connector.roles
