"""Compensation Normalizer Module."""

import re
from src.config import settings
from src.models.lead import Compensation


class CompensationNormalizer:
    """Parses raw salary and rate text and computes daily EUR equivalent."""

    RATES_TO_EUR = {
        "EUR": 1.0,
        "GBP": 1.17,
        "USD": 0.92,
        "CHF": 1.06,
        "AED": 0.25,
        "SAR": 0.245,
    }

    # Regex patterns for matching compensation in text
    CURRENCY_SYMBOLS = {
        "€": "EUR",
        "£": "GBP",
        "$": "USD",
        "chf": "CHF",
        "aed": "AED",
        "sar": "SAR",
        "eur": "EUR",
        "gbp": "GBP",
        "usd": "USD",
    }

    # Prioritize rate patterns with explicit currency or rate prefixes
    # Avoid matching contract duration like "6 mois" or "12 months" without currency or rate tag
    EXPLICIT_RATE_RX = re.compile(
        r"(?:tjm\s*:?\s*|rate\s*:?\s*|salary\s*:?\s*|budget\s*:?\s*|remuneration\s*:?\s*)"
        r"(?P<curr1>€|£|\$|eur|gbp|usd|chf|aed|sar)?\s*"
        r"(?P<val1>\d{2,4}(?:[.,]\d{3})*|\d+)\s*"
        r"(?:(?:-|to|à|–)\s*(?P<val2>\d{2,4}(?:[.,]\d{3})*|\d+)\s*)?"
        r"(?P<curr2>€|£|\$|eur|gbp|usd|chf|aed|sar)?\s*"
        r"(?:/(?:jour|day|j|d|heure|hour|h|mois|month|m|yr|year)|per\s*(?:day|hour|month|year)|par\s*(?:jour|heure|mois))?",
        re.I,
    )

    CURRENCY_FIRST_RX = re.compile(
        r"(?P<curr1>€|£|\$|eur|gbp|usd|chf|aed|sar)\s*"
        r"(?P<val1>\d{2,4}(?:[.,]\d{3})*|\d+)\s*"
        r"(?:(?:-|to|à|–)\s*(?P<val2>\d{2,4}(?:[.,]\d{3})*|\d+)\s*)?"
        r"(?:/(?:jour|day|j|d|heure|hour|h|mois|month|m|yr|year)|per\s*(?:day|hour|month|year)|par\s*(?:jour|heure|mois))?",
        re.I,
    )

    CURRENCY_SUFFIX_RX = re.compile(
        r"(?P<val1>\d{2,4}(?:[.,]\d{3})*|\d+)\s*"
        r"(?:(?:-|to|à|–)\s*(?P<val2>\d{2,4}(?:[.,]\d{3})*|\d+)\s*)?"
        r"(?P<curr2>€|£|\$|eur|gbp|usd|chf|aed|sar)\s*"
        r"(?:/(?:jour|day|j|d|heure|hour|h|mois|month|m|yr|year)|per\s*(?:day|hour|month|year)|par\s*(?:jour|heure|mois))?",
        re.I,
    )

    def _clean_number(self, s: str) -> float:
        if not s:
            return 0.0
        cleaned = s.replace(",", "").replace(".", "").strip()
        # Handle decimal like 800.00
        if "." in s and len(s.split(".")[-1]) == 2:
            cleaned = s.replace(",", "")
            return float(cleaned)
        return float(cleaned)

    def extract_and_normalize(self, text: str, explicit_str: str | None = None) -> Compensation:
        target_str = explicit_str or text or ""

        # Try matching in order of specificity:
        # 1. Explicit rate prefix (e.g. "TJM 850 - 950 €")
        # 2. Currency symbol first (e.g. "£750/day", "$100/hour")
        # 3. Currency symbol suffix (e.g. "800 € / jour")
        match = (
            self.EXPLICIT_RATE_RX.search(target_str)
            or self.CURRENCY_FIRST_RX.search(target_str)
            or self.CURRENCY_SUFFIX_RX.search(target_str)
        )

        if not match:
            return Compensation(is_high_yield=False)

        raw_curr = (match.groupdict().get("curr1") or match.groupdict().get("curr2") or "").lower()
        currency = self.CURRENCY_SYMBOLS.get(raw_curr, "EUR")

        try:
            val1 = self._clean_number(match.group("val1"))
            val2 = self._clean_number(match.group("val2")) if match.group("val2") else None
        except Exception:
            return Compensation(is_high_yield=False)

        if val1 <= 0:
            return Compensation(is_high_yield=False)

        # Infer period
        period = "day"
        matched_text = match.group(0).lower()
        if any(h in matched_text for h in ["heure", "hour", "/h"]):
            period = "hour"
        elif any(m in matched_text for m in ["mois", "month", "/m"]):
            period = "month"
        elif any(y in matched_text for y in ["year", "yr", "/year"]):
            period = "year"
        else:
            # Default by value heuristic
            if val1 < 250:
                period = "hour"
            elif val1 > 5000:
                period = "month"
            else:
                period = "day"

        # Compute average amount
        amount = (val1 + val2) / 2 if val2 else val1

        # Convert to daily rate
        if period == "hour":
            daily_amount = amount * 8.0
        elif period == "month":
            daily_amount = amount / 20.0
        elif period == "year":
            daily_amount = amount / 220.0
        else:
            daily_amount = amount

        # Convert to EUR
        multiplier = self.RATES_TO_EUR.get(currency, 1.0)
        daily_rate_eur = round(daily_amount * multiplier, 2)

        is_high_yield = daily_rate_eur >= settings.min_high_yield_rate_eur

        return Compensation(
            raw_str=match.group(0).strip(),
            currency=currency,
            min_amount=val1,
            max_amount=val2 or val1,
            period=period,
            daily_rate_eur=daily_rate_eur,
            is_high_yield=is_high_yield,
        )
