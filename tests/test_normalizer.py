"""Tests for compensation normalizer."""

from src.pipeline.normalizer import CompensationNormalizer


def test_normalize_tjm_eur():
    normalizer = CompensationNormalizer()
    text = "Mission longue durée, TJM 800 - 900 € selon profil."
    comp = normalizer.extract_and_normalize(text)
    assert comp.currency == "EUR"
    assert comp.min_amount == 800.0
    assert comp.max_amount == 900.0
    assert comp.daily_rate_eur == 850.0
    assert comp.is_high_yield is True  # 850 >= 700


def test_normalize_gbp_day_rate():
    normalizer = CompensationNormalizer()
    text = "Rate: £700/day Outside IR35"
    comp = normalizer.extract_and_normalize(text)
    assert comp.currency == "GBP"
    assert comp.min_amount == 700.0
    assert comp.daily_rate_eur == round(700.0 * 1.18, 2)
    assert comp.is_high_yield is True  # 826 >= 700


def test_normalize_swiss_chf_rate():
    normalizer = CompensationNormalizer()
    # Swiss daily rate
    text = "Mandat freelance: CHF 1'200 / jour sur Nyon / Genève."
    comp = normalizer.extract_and_normalize(text)
    assert comp.currency == "CHF"
    assert comp.min_amount == 1200.0
    assert comp.daily_rate_eur == round(1200.0 * 1.06, 2)
    assert comp.is_high_yield is True  # 1272 >= 700


def test_normalize_swiss_chf_annual():
    normalizer = CompensationNormalizer()
    # Swiss annual converted to daily
    text = "Budget: CHF 154'000 / year (Swiss Francs)"
    comp = normalizer.extract_and_normalize(text)
    assert comp.currency == "CHF"
    # 154000 / 220 = 700 CHF/day * 1.06 = 742 EUR/day
    assert comp.daily_rate_eur == 742.0
    assert comp.is_high_yield is True


def test_normalize_aed_day_rate():
    normalizer = CompensationNormalizer()
    text = "Remuneration: 3,500 AED / day (tax-free Dubai contract)"
    comp = normalizer.extract_and_normalize(text)
    assert comp.currency == "AED"
    assert comp.min_amount == 3500.0
    # 3500 * 0.25 = 875 EUR/day
    assert comp.daily_rate_eur == 875.0
    assert comp.is_high_yield is True


def test_normalize_usd_hourly_rate():
    normalizer = CompensationNormalizer()
    text = "Budget: $100/hour, 40 hours per week contract."
    comp = normalizer.extract_and_normalize(text)
    assert comp.currency == "USD"
    # 100/h * 8h = 800 USD/day * 0.92 = 736 EUR/day
    assert comp.daily_rate_eur == 736.0
    assert comp.is_high_yield is True


def test_normalize_unstated_rate():
    normalizer = CompensationNormalizer()
    text = "Compensation is competitive and will be discussed during initial interview."
    comp = normalizer.extract_and_normalize(text)
    assert comp.daily_rate_eur is None
    assert comp.is_high_yield is False


def test_normalize_swiss_salary_range_and_contract_rate():
    """Verify Swiss annual salary range properly converts at 220 working days/yr."""
    normalizer = CompensationNormalizer()
    text = (
        "Contract / Rate: CHF 110'000 - CHF 115'000 / year (Swiss Francs)\n"
        "Technologies: AI, Cloud, JIRA"
    )
    comp = normalizer.extract_and_normalize(text)
    assert comp.currency == "CHF"
    assert comp.min_amount == 110000.0
    assert comp.max_amount == 115000.0
    assert comp.period == "year"
    # Midpoint: 112,500 CHF / 220 days = 511.36 CHF/day * 1.06 = 542.05 EUR/day
    assert comp.daily_rate_eur == 542.05
    assert comp.is_high_yield is False  # 542.05 < 700 EUR/day threshold


def test_normalize_legacy_malformed_swiss_rate():
    """Verify legacy malformed concatenation 110000'000 recovers cleanly without 1100 truncation."""
    normalizer = CompensationNormalizer()
    text = "Contract / Rate: CHF 110000'000 - CHF 115000'000 / year (Swiss Francs)"
    comp = normalizer.extract_and_normalize(text)
    assert comp.currency == "CHF"
    assert comp.min_amount == 110000.0
    assert comp.max_amount == 115000.0
    assert comp.period == "year"
    assert comp.daily_rate_eur == 542.05


def test_normalize_usd_annual_salary_range():
    """Verify unformatted USD annual range converts cleanly at 220 working days."""
    normalizer = CompensationNormalizer()
    text = "Salary / Rate: $140000 - $180000 / year"
    comp = normalizer.extract_and_normalize(text)
    assert comp.currency == "USD"
    assert comp.min_amount == 140000.0
    assert comp.max_amount == 180000.0
    assert comp.period == "year"
    # Midpoint: 160,000 USD / 220 days = 727.27 USD/day * 0.92 = 669.09 EUR/day
    assert comp.daily_rate_eur == 669.09

