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
    assert comp.daily_rate_eur == round(700.0 * 1.17, 2)
    assert comp.is_high_yield is True  # 819 >= 700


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
