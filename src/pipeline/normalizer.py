"""Compensation Normalizer Module.

Extracts stated compensation across Swiss Francs (CHF), British Pounds (GBP),
Euros (EUR), US Dollars (USD), and Gulf currencies (AED, SAR, QAR),
and computes daily EUR equivalent for threshold filtering.
"""

import re
from src.config import settings
from src.models.lead import Compensation


class CompensationNormalizer:
    """Parses raw salary and rate text and computes daily EUR equivalent."""

    RATES_TO_EUR = {
        "EUR": 1.0,
        "GBP": 1.18,
        "USD": 0.92,
        "CHF": 1.06,
        "SGD": 0.70,
        "AED": 0.25,
        "SAR": 0.245,
        "QAR": 0.25,
    }

    CURRENCY_SYMBOLS = {
        "€": "EUR",
        "£": "GBP",
        "$": "USD",
        "s$": "SGD",
        "sgd": "SGD",
        "chf": "CHF",
        "aed": "AED",
        "sar": "SAR",
        "qar": "QAR",
        "eur": "EUR",
        "gbp": "GBP",
        "usd": "USD",
    }

    # Regex patterns for matching compensation in text
    EXPLICIT_RATE_RX = re.compile(
        r"(?:contract\s*(?:/\s*)?rate\s*:?\s*|tjm\s*:?\s*|rate\s*:?\s*|salary\s*:?\s*|budget\s*:?\s*|remuneration\s*:?\s*|tagessatz\s*:?\s*|honoraires\s*:?\s*|vergütung\s*:?\s*)"
        r"(?P<curr1>€|£|\$|s\$|eur|gbp|usd|chf|sgd|aed|sar|qar)?\s*"
        r"(?P<val1>\d{1,3}(?:['.,\s]\d{3})+|\d+)\s*(?P<k1>k)?\s*"
        r"(?:(?:-|to|à|–|bis)\s*(?:€|£|\$|s\$|eur|gbp|usd|chf|sgd|aed|sar|qar)?\s*(?P<val2>\d{1,3}(?:['.,\s]\d{3})+|\d+)\s*(?P<k2>k)?\s*)?"
        r"(?P<curr2>€|£|\$|s\$|eur|gbp|usd|chf|sgd|aed|sar|qar)?\s*"
        r"(?:/\s*(?:jour|day|j|d|tag|heure|hour|h|stunde|mois|month|m|monat|yr|year|jahr|an|annum)|per\s*(?:day|hour|month|year|annum|tag|stunde|monat|jahr)|p\.?a\.?|pd|p/d|par\s*(?:jour|heure|mois|an)|pro\s*(?:tag|stunde|monat|jahr))?",
        re.I,
    )

    CURRENCY_FIRST_RX = re.compile(
        r"(?P<curr1>€|£|\$|s\$|eur|gbp|usd|chf|sgd|aed|sar|qar)\s*"
        r"(?P<val1>\d{1,3}(?:['.,\s]\d{3})+|\d+)\s*(?P<k1>k)?\s*"
        r"(?:(?:-|to|à|–|bis)\s*(?:€|£|\$|s\$|eur|gbp|usd|chf|sgd|aed|sar|qar)?\s*(?P<val2>\d{1,3}(?:['.,\s]\d{3})+|\d+)\s*(?P<k2>k)?\s*)?"
        r"(?P<curr2>€|£|\$|s\$|eur|gbp|usd|chf|sgd|aed|sar|qar)?\s*"
        r"(?:/\s*(?:jour|day|j|d|tag|heure|hour|h|stunde|mois|month|m|monat|yr|year|jahr|an|annum)|per\s*(?:day|hour|month|year|annum|tag|stunde|monat|jahr)|p\.?a\.?|pd|p/d|par\s*(?:jour|heure|mois|an)|pro\s*(?:tag|stunde|monat|jahr))?",
        re.I,
    )

    CURRENCY_SUFFIX_RX = re.compile(
        r"(?P<val1>\d{1,3}(?:['.,\s]\d{3})+|\d+)\s*(?P<k1>k)?\s*"
        r"(?:(?:-|to|à|–|bis)\s*(?:€|£|\$|s\$|eur|gbp|usd|chf|sgd|aed|sar|qar)?\s*(?P<val2>\d{1,3}(?:['.,\s]\d{3})+|\d+)\s*(?P<k2>k)?\s*)?"
        r"(?P<curr2>€|£|\$|s\$|eur|gbp|usd|chf|sgd|aed|sar|qar)\s*"
        r"(?:/\s*(?:jour|day|j|d|tag|heure|hour|h|stunde|mois|month|m|monat|yr|year|jahr|an|annum)|per\s*(?:day|hour|month|year|annum|tag|stunde|monat|jahr)|p\.?a\.?|pd|p/d|par\s*(?:jour|heure|mois|an)|pro\s*(?:tag|stunde|monat|jahr))?",
        re.I,
    )

    def _clean_number(self, s: str, is_k: bool = False) -> float:
        if not s:
            return 0.0
        # Remove Swiss apostrophes, spaces, and commas
        cleaned = s.replace("'", "").replace(" ", "").replace(",", "").strip()
        # Handle decimal point like 800.00
        if "." in cleaned:
            parts = cleaned.split(".")
            if len(parts[-1]) == 2:
                num = float(cleaned)
                return num * 1000.0 if is_k else num
            cleaned = cleaned.replace(".", "")

        val = float(cleaned) if cleaned else 0.0
        # Guard against corrupted thousands concatenation (e.g. 110000'000 = 110,000,000)
        if val >= 10_000_000 and val % 1000 == 0:
            val = val / 1000.0
        return val * 1000.0 if is_k else val

    def extract_and_normalize(self, text: str, explicit_str: str | None = None) -> Compensation:
        target_str = explicit_str or text or ""
        # Clean legacy malformed duplicate thousands (e.g. 110000'000 -> 110000)
        target_str = re.sub(r"(\d{4,6})'000\b", r"\1", target_str)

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
            k1 = bool(match.groupdict().get("k1"))
            k2 = bool(match.groupdict().get("k2"))
            val1 = self._clean_number(match.group("val1"), is_k=k1)
            val2 = self._clean_number(match.group("val2"), is_k=k2) if match.group("val2") else None
        except Exception:
            return Compensation(is_high_yield=False)

        if val1 <= 0:
            return Compensation(is_high_yield=False)

        # Infer period
        period = "day"
        matched_text = match.group(0).lower()
        full_context = target_str.lower()
        if any(h in matched_text for h in ["heure", "hour", "/h", "stunde"]):
            period = "hour"
        elif any(m in matched_text for m in ["mois", "month", "/m", "monat"]):
            period = "month"
        elif any(y in matched_text for y in ["year", "yr", "/year", "jahr", "annum", "p.a", "per annum"]):
            period = "year"
        elif any(d in matched_text for d in ["jour", "day", "/j", "/d", "pd", "p/d", "tag", "tagessatz"]):
            period = "day"
        elif any(y in full_context for y in ["/ year", "/year", "/ yr", "/yr", "per year", "per annum", "p.a.", "p.a", "jährlich", "pro jahr"]):
            period = "year"
        else:
            # Default by value heuristic
            if val1 < 250:
                period = "hour"
            elif val1 > 5000:
                period = "year" if val1 >= 40000 else "month"
            else:
                period = "day"

        # Compute average amount
        amount = (val1 + val2) / 2 if val2 else val1

        # Convert to daily rate (220 billable / working days per year for annual salaries)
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
        annual_eur = round((amount if period == "year" else (daily_amount * 220.0)) * multiplier, 2)

        is_high_yield = daily_rate_eur >= settings.min_high_yield_rate_eur

        return Compensation(
            raw_str=match.group(0).strip(),
            currency=currency,
            min_amount=val1,
            max_amount=val2 or val1,
            period=period,
            daily_rate_eur=daily_rate_eur,
            annual_eur=annual_eur,
            is_high_yield=is_high_yield,
        )
