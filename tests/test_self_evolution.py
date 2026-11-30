"""Unit tests for Self-Evolution Engine: Portal Fingerprinter and Learned Rates Registry."""

from src.connectors.universal_ats import UniversalATSConnector
from src.pipeline.learned_rates import LearnedRatesRegistry
from src.pipeline.normalizer import CompensationNormalizer
from src.scout.portal_fingerprinter import PortalFingerprinter


def test_portal_fingerprinter_direct_urls(tmp_path):
    """Verify ATS detection from direct Greenhouse, Lever, and Ashby URLs."""
    reg_file = tmp_path / "test_fingerprints.json"
    ats_conn = UniversalATSConnector()
    fingerprinter = PortalFingerprinter(registry_path=reg_file, ats_connector=ats_conn)

    # 1. Greenhouse URL
    res_gh = fingerprinter.fingerprint_url("https://boards.greenhouse.io/spotify/jobs/456789")
    assert res_gh.is_detected is True
    assert res_gh.ats_type == "greenhouse"
    assert res_gh.board_token == "spotify"
    assert "spotify" in ats_conn.boards["greenhouse"]

    # 2. Lever URL
    res_lev = fingerprinter.fingerprint_url("https://jobs.lever.co/revolut/12345-abc")
    assert res_lev.is_detected is True
    assert res_lev.ats_type == "lever"
    assert res_lev.board_token == "revolut"
    assert "revolut" in ats_conn.boards["lever"]

    # 3. Ashby URL
    res_ash = fingerprinter.fingerprint_url("https://jobs.ashbyhq.com/openai/98765")
    assert res_ash.is_detected is True
    assert res_ash.ats_type == "ashby"
    assert res_ash.board_token == "openai"
    assert "openai" in ats_conn.boards["ashby"]


def test_portal_fingerprinter_embedded_html(tmp_path):
    """Verify ATS detection from embedded iframes or scripts on custom career domains."""
    reg_file = tmp_path / "test_fingerprints_html.json"
    ats_conn = UniversalATSConnector()
    fingerprinter = PortalFingerprinter(registry_path=reg_file, ats_connector=ats_conn)

    custom_html = """
    <html>
    <head><title>Join Stripe Careers</title></head>
    <body>
        <h1>Work with us</h1>
        <script src="https://boards.greenhouse.io/embed/job_board.js?for=stripe"></script>
    </body>
    </html>
    """

    res = fingerprinter.fingerprint_url("https://stripe.com/jobs", html_content=custom_html)
    assert res.is_detected is True
    assert res.ats_type == "greenhouse"
    assert res.board_token == "stripe"
    assert "stripe" in ats_conn.boards["greenhouse"]


def test_learned_rates_registry_decomposition(tmp_path):
    """Verify foreign currency decomposition into daily EUR rate."""
    reg_file = tmp_path / "test_learned_rates.json"
    normalizer = CompensationNormalizer()
    registry = LearnedRatesRegistry(registry_path=reg_file, normalizer=normalizer)

    # Brazilian PJ: R$ 20.000 / month -> divided by 20 days = R$ 1.000/day -> * 0.16 = ~€160/day
    daily_eur_brl = registry.calculate_daily_rate_eur(amount=20000.0, currency="BRL", period="month")
    assert round(daily_eur_brl, 1) == 160.0

    # Hourly USD: $120 / hour -> * 8 hours = $960/day -> * 0.92 = ~€883/day
    daily_eur_usd = registry.calculate_daily_rate_eur(amount=120.0, currency="USD", period="hour")
    assert round(daily_eur_usd, 1) == 883.2


def test_learned_rates_registry_dynamic_learning(tmp_path):
    """Verify runtime learning of new foreign currencies and formulas."""
    reg_file = tmp_path / "test_learned_rates_dyn.json"
    normalizer = CompensationNormalizer()
    registry = LearnedRatesRegistry(registry_path=reg_file, normalizer=normalizer)

    # Learn Swedish Krona (SEK) hourly contract rate: 1,100 SEK / hour (~0.088 EUR)
    registry.register_learned_rate(
        currency="SEK",
        period="hour",
        divisor_to_day=0.125,  # 8 hours/day
        eur_rate=0.088,
        symbol="kr",
    )

    daily_eur = registry.calculate_daily_rate_eur(amount=1000.0, currency="SEK", period="hour")
    # 1000 / 0.125 = 8000 SEK/day * 0.088 = ~704 EUR/day
    assert round(daily_eur, 1) == 704.0
    assert "SEK" in normalizer.RATES_TO_EUR
