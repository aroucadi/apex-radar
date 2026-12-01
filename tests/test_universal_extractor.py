"""Unit tests for Universal DOM-Free Extractor and ContentReducer."""

from unittest.mock import MagicMock

from src.pipeline.content_reducer import ContentReducer
from src.pipeline.universal_extractor import UniversalURLExtractor


def test_content_reducer_strips_scripts_and_nav_boilerplate():
    """Verify that ContentReducer eliminates scripts, styles, cookies, headers, and footers."""
    messy_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Careers at Fintech Corp</title>
        <script>console.log("analytics tracking code");</script>
        <style>body { background: #fff; }</style>
    </head>
    <body>
        <div id="cookie-banner" class="cookie-notice">
            <p>We use cookies to track everything. Accept cookies?</p>
            <button>Accept</button>
        </div>
        <header class="main-navbar">
            <nav>
                <a href="/home">Home</a>
                <a href="/about">About Us</a>
                <a href="/contact">Contact</a>
            </nav>
        </header>
        <main class="job-container">
            <h1>Lead AI Delivery Architect</h1>
            <p class="company-tag">Fintech Corp · London / Remote</p>
            <div class="salary-box">
                <p>Contract Modality: Outside IR35</p>
                <p>Day Rate: £850 - £950 / day</p>
            </div>
            <div class="description">
                <p>Leading enterprise GenAI delivery across digital banking squads.</p>
                <p>Deliverables: multi-agent architectures, LeSS agile scaling, and executive governance.</p>
            </div>
        </main>
        <footer class="site-footer">
            <p>&copy; 2026 Fintech Corp. All rights reserved.</p>
            <div class="social-share">Share on LinkedIn</div>
        </footer>
    </body>
    </html>
    """

    clean_text = ContentReducer.reduce_html(messy_html)

    # Core content must be preserved
    assert "Lead AI Delivery Architect" in clean_text
    assert "Fintech Corp" in clean_text
    assert "Outside IR35" in clean_text
    assert "£850 - £950 / day" in clean_text
    assert "multi-agent architectures" in clean_text

    # Boilerplate must be cleanly stripped
    assert "analytics tracking code" not in clean_text
    assert "background: #fff" not in clean_text
    assert "Accept cookies" not in clean_text
    assert "About Us" not in clean_text
    assert "All rights reserved" not in clean_text


def test_universal_extractor_fallback_german_contract():
    """Verify German contract extraction via fallback heuristics."""
    german_posting = """
    Lead Cloud Solutions Architect bei Siemens
    Frankfurt am Main / 100% Home-Office
    Vertragsart: Freiberuflich / B2B Consulting
    Tagessatz: 850 € - 950 € / Tag
    Start: Sofort, Laufzeit 6 Monate
    Aufgaben:
    - Architektur von Azure Cloud Landing Zones
    - Einführung von Terraform & CI/CD Pipelines
    - Beratung des Managements zur Cloud Governance
    """

    extractor = UniversalURLExtractor(api_key=None)  # Force heuristic fallback
    raw_posting = extractor.extract_from_text(german_posting, source_url="https://siemens.de/jobs/123")

    assert raw_posting.title == "Lead Cloud Solutions Architect bei Siemens"
    assert raw_posting.company == "Siemens"
    assert raw_posting.location_raw == "100% Remote"
    assert "Freiberuflich" in raw_posting.full_text
    assert "EUR" in raw_posting.full_text or "€" in raw_posting.full_text
    assert "850" in raw_posting.full_text


def test_universal_extractor_fallback_uk_outside_ir35():
    """Verify UK Outside IR35 contract extraction via fallback heuristics."""
    uk_posting = """
    Senior GenAI & Data Platform Architect at Revolut
    Location: London / Hybrid
    Contract Rate: £750 - £850 per day (Outside IR35)
    Duration: 12 months rolling
    Scope: Leading agentic LLM implementation across core risk and compliance microservices.
    """

    extractor = UniversalURLExtractor(api_key=None)
    raw_posting = extractor.extract_from_text(uk_posting, source_url="https://revolut.com/careers/genai-lead")

    assert "GenAI" in raw_posting.title
    assert "Revolut" in raw_posting.company
    assert "OUTSIDE_IR35" in raw_posting.full_text
    assert "GBP 750 - 850 / day" in raw_posting.full_text
    assert raw_posting.raw_url == "https://revolut.com/careers/genai-lead"


def test_universal_extractor_fallback_brazil_pj():
    """Verify Brazilian PJ B2B contract extraction via fallback heuristics."""
    brazil_posting = """
    Arquiteto de Dados e Governança na Nubank
    Local: São Paulo / Teletrabalho (100% Remoto)
    Modalidade: Contrato PJ (Pessoa Jurídica)
    Remuneração: R$ 18.000 / mês
    Atribuições:
    - Desenhar arquitetura Lakehouse com Databricks
    - Adequação e conformidade com LGPD e BACEN 4893
    """

    extractor = UniversalURLExtractor(api_key=None)
    raw_posting = extractor.extract_from_text(brazil_posting, source_url="https://nubank.com.br/carreiras/pj-123")

    assert "Arquiteto" in raw_posting.title
    assert "Nubank" in raw_posting.company
    assert "PJ" in raw_posting.full_text
    assert "BRL 18000 / month" in raw_posting.full_text
    assert raw_posting.location_raw == "100% Remote"


def test_universal_extractor_gemini_structured_mocked():
    """Verify structured Gemini extraction maps properly to RawPosting."""
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.text = """
    {
      "title": "Interim Director of SOX 404 & Internal Audit",
      "company": "Novartis AG",
      "location": "Basel / Hybrid",
      "is_contract": true,
      "contract_modality": "interim",
      "currency": "CHF",
      "min_rate": 1400.0,
      "max_rate": 1600.0,
      "rate_period": "day",
      "required_skills": ["SOX 404", "ITGC", "SAP S/4HANA", "IFRS"],
      "clean_description": "Leading interim audit and risk mitigation for Swiss healthcare conglomerate."
    }
    """
    mock_client.models.generate_content.return_value = mock_response

    extractor = UniversalURLExtractor(api_key="mock_key")
    extractor.client = mock_client

    raw_posting = extractor.extract_from_text("Dummy raw text", source_url="https://novartis.com/jobs/audit")

    assert raw_posting.title == "Interim Director of SOX 404 & Internal Audit"
    assert raw_posting.company == "Novartis AG"
    assert raw_posting.location_raw == "Basel / Hybrid"
    assert "CHF 1400 - 1600 / day" in raw_posting.full_text
    assert "INTERIM (is_contract=True)" in raw_posting.full_text


def test_universal_extractor_from_url_mocked():
    """Verify full extract_from_url pipeline with mocked HTTP client."""
    html_page = """
    <html><body>
        <h1>Virtual CISO & Advisory Partner</h1>
        <p>Organization: Global Security Advisors at Dubai</p>
        <p>Engagement: B2B Consulting Retainer · AED 6,000 / day</p>
        <p>Remote: 100% Remote across MENA region</p>
    </body></html>
    """

    mock_http_client = MagicMock()
    mock_resp = MagicMock()
    mock_resp.text = html_page
    mock_resp.status_code = 200
    mock_http_client.get.return_value = mock_resp

    extractor = UniversalURLExtractor(api_key=None)
    raw_posting = extractor.extract_from_url("https://advisors.ae/roles/ciso", client=mock_http_client)

    assert "Virtual CISO" in raw_posting.title
    assert "Global Security Advisors" in raw_posting.company
    assert "B2B" in raw_posting.full_text or "CONTRACT" in raw_posting.full_text
