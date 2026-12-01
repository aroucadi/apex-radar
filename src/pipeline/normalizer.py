"""Compensation Normalizer Module.

Extracts stated compensation across Swiss Francs (CHF), British Pounds (GBP),
Euros (EUR), US Dollars (USD), Gulf currencies (AED, SAR, QAR), Singapore Dollars (SGD),
Brazilian Reais (BRL), New Taiwan Dollars (TWD), Japanese Yen (JPY), and any dynamically
registered global currencies, and computes daily EUR equivalent for threshold filtering.
"""

import re
from typing import ClassVar
from src.config import settings
from src.models.lead import Compensation


class CompensationNormalizer:
    """Parses raw salary and rate text and computes daily EUR equivalent."""

    RATES_TO_EUR: ClassVar[dict[str, float]] = {
        "EUR": 1.0,
        "GBP": 1.18,
        "USD": 0.92,
        "CHF": 1.06,
        "SGD": 0.70,
        "AED": 0.25,
        "SAR": 0.245,
        "QAR": 0.25,
        "BRL": 0.16,
        "TWD": 0.029,
        "JPY": 0.0061,
        "CAD": 0.68,
        "AUD": 0.60,
        "PLN": 0.23,
        "INR": 0.011,
    }

    CURRENCY_SYMBOLS: ClassVar[dict[str, str]] = {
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
        "r$": "BRL",
        "brl": "BRL",
        "reais": "BRL",
        "nt$": "TWD",
        "twd": "TWD",
        "ntd": "TWD",
        "¥": "JPY",
        "jpy": "JPY",
        "c$": "CAD",
        "cad": "CAD",
        "a$": "AUD",
        "aud": "AUD",
        "zł": "PLN",
        "pln": "PLN",
        "₹": "INR",
        "inr": "INR",
    }

    EXPLICIT_RATE_RX: ClassVar[re.Pattern]
    CURRENCY_FIRST_RX: ClassVar[re.Pattern]
    CURRENCY_SUFFIX_RX: ClassVar[re.Pattern]

    @classmethod
    def _compile_regexes(cls) -> None:
        # Sort symbols descending by length so multi-character prefixes like 'nt$', 's$', 'r$' match before '$'
        symbols_pat = "|".join(re.escape(k) for k in sorted(cls.CURRENCY_SYMBOLS.keys(), key=len, reverse=True))

        prefix_pat = (
            r"(?:contract\s*(?:/\s*)?rate\s*:?\s*|tjm\s*:?\s*|rate\s*:?\s*|salary\s*:?\s*|budget\s*:?\s*|"
            r"remuneration\s*:?\s*|tagessatz\s*:?\s*|honoraires\s*:?\s*|vergütung\s*:?\s*|valor\s*:?\s*|"
            r"taxa\s*:?\s*|salário\s*:?\s*)"
        )
        period_pat = (
            r"(?:/\s*(?:jour|day|j|d|tag|heure|hour|h|stunde|mois|month|m|monat|yr|year|jahr|an|annum|dia|mês|mes|ano|hora)|"
            r"per\s*(?:day|hour|month|year|annum|tag|stunde|monat|jahr|dia|mes|ano)|"
            r"p\.?a\.?|pd|p/d|par\s*(?:jour|heure|mois|an)|pro\s*(?:tag|stunde|monat|jahr)|por\s*(?:dia|mês|mes|ano|hora))?"
        )

        cls.EXPLICIT_RATE_RX = re.compile(
            rf"{prefix_pat}"
            rf"(?P<curr1>{symbols_pat})?\s*"
            r"(?P<val1>\d{1,3}(?:['.,\s]\d{3})+|\d+)\s*(?P<k1>k)?\s*"
            rf"(?:(?:-|to|à|–|bis|ate|até)\s*(?:{symbols_pat})?\s*(?P<val2>\d{{1,3}}(?:['.,\s]\d{{3}})+|\d+)\s*(?P<k2>k)?\s*)?"
            rf"(?P<curr2>{symbols_pat})?\s*"
            rf"{period_pat}",
            re.I,
        )

        cls.CURRENCY_FIRST_RX = re.compile(
            rf"(?P<curr1>{symbols_pat})\s*"
            r"(?P<val1>\d{1,3}(?:['.,\s]\d{3})+|\d+)\s*(?P<k1>k)?\s*"
            rf"(?:(?:-|to|à|–|bis|ate|até)\s*(?:{symbols_pat})?\s*(?P<val2>\d{{1,3}}(?:['.,\s]\d{{3}})+|\d+)\s*(?P<k2>k)?\s*)?"
            rf"(?P<curr2>{symbols_pat})?\s*"
            rf"{period_pat}",
            re.I,
        )

        cls.CURRENCY_SUFFIX_RX = re.compile(
            r"(?P<val1>\d{1,3}(?:['.,\s]\d{3})+|\d+)\s*(?P<k1>k)?\s*"
            rf"(?:(?:-|to|à|–|bis|ate|até)\s*(?:{symbols_pat})?\s*(?P<val2>\d{{1,3}}(?:['.,\s]\d{{3}})+|\d+)\s*(?P<k2>k)?\s*)?"
            rf"(?P<curr2>{symbols_pat})\s*"
            rf"{period_pat}",
            re.I,
        )

    @classmethod
    def register_currency(cls, code: str, symbols: list[str], eur_rate: float) -> None:
        """Dynamically learn and register a new global currency into normalizer."""
        clean_code = code.upper().strip()
        cls.RATES_TO_EUR[clean_code] = eur_rate
        for sym in symbols:
            cls.CURRENCY_SYMBOLS[sym.lower().strip()] = clean_code
        cls.CURRENCY_SYMBOLS[clean_code.lower()] = clean_code
        cls._compile_regexes()

    def __init__(self):
        # Ensure regexes are compiled
        if not hasattr(self.__class__, "EXPLICIT_RATE_RX") or self.EXPLICIT_RATE_RX is None:
            self._compile_regexes()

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
        if any(h in matched_text for h in ["heure", "hour", "/h", "stunde", "hora"]):
            period = "hour"
        elif any(m in matched_text for m in ["mois", "month", "/m", "monat", "mês", "mes"]):
            period = "month"
        elif any(y in matched_text for y in ["year", "yr", "/year", "jahr", "annum", "p.a", "per annum", "ano"]):
            period = "year"
        elif any(d in matched_text for d in ["jour", "day", "/j", "/d", "pd", "p/d", "tag", "tagessatz", "dia"]):
            period = "day"
        elif any(y in full_context for y in ["/ year", "/year", "/ yr", "/yr", "per year", "per annum", "p.a.", "p.a", "jährlich", "pro jahr", "por ano"]):
            period = "year"
        else:
            # Default by value heuristic
            if val1 < 250:
                period = "hour"
            elif val1 > 6000:
                period = "year" if val1 >= 40000 else "month"
            else:
                period = "day"

        # Compute average amount
        amount = (val1 + val2) / 2 if val2 else val1

        # Convert to daily rate (220 billable / working days per year for annual salaries, 20 billable days/month)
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


# Initialize class regexes on module load
CompensationNormalizer._compile_regexes()
