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
