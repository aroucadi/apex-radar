"""Learned Rates and Dynamic Currency Normalization Registry.

Maintains self-evolving compensation decomposition formulas for foreign contracting modalities
(e.g., Brazilian PJ monthly retainers, Japanese monthly advisory caps, GCC daily retainers).
Automatically updates CompensationNormalizer with newly learned currency multipliers and divisors.
"""

import json
import logging
from pathlib import Path
from typing import Any, ClassVar

from src.config import settings
from src.pipeline.normalizer import CompensationNormalizer

logger = logging.getLogger(__name__)


class LearnedRatesRegistry:
    """Registry of learned compensation formulas, divisors, and currency exchange rates."""

    DEFAULT_FORMULAS: ClassVar[dict[str, dict[str, Any]]] = {
        "BRL_month": {"currency": "BRL", "period": "month", "divisor_to_day": 20.0, "eur_rate": 0.16},
        "JPY_month": {"currency": "JPY", "period": "month", "divisor_to_day": 20.0, "eur_rate": 0.0062},
        "AED_month": {"currency": "AED", "period": "month", "divisor_to_day": 20.0, "eur_rate": 0.25},
        "TWD_month": {"currency": "TWD", "period": "month", "divisor_to_day": 20.0, "eur_rate": 0.029},
        "USD_hour": {"currency": "USD", "period": "hour", "divisor_to_day": 0.125, "eur_rate": 0.92},  # 8 hrs
        "EUR_hour": {"currency": "EUR", "period": "hour", "divisor_to_day": 0.125, "eur_rate": 1.0},
        "GBP_hour": {"currency": "GBP", "period": "hour", "divisor_to_day": 0.125, "eur_rate": 1.17},
    }

    def __init__(
        self,
        registry_path: Path | None = None,
        normalizer: CompensationNormalizer | None = None,
    ):
        self.registry_path = registry_path or (settings.data_dir / "learned_rate_rules.json")
        self.normalizer = normalizer or CompensationNormalizer()
        self.formulas: dict[str, dict[str, Any]] = self._load_formulas()

    def _load_formulas(self) -> dict[str, dict[str, Any]]:
        if not self.registry_path.exists():
            return dict(self.DEFAULT_FORMULAS)
        try:
            stored = json.loads(self.registry_path.read_text(encoding="utf-8"))
            merged = dict(self.DEFAULT_FORMULAS)
            merged.update(stored)
            return merged
        except Exception as e:
            logger.warning(f"LearnedRatesRegistry: Failed to load formulas: {e}")
            return dict(self.DEFAULT_FORMULAS)

    def save_formulas(self) -> None:
        try:
            self.registry_path.parent.mkdir(parents=True, exist_ok=True)
            self.registry_path.write_text(json.dumps(self.formulas, indent=2), encoding="utf-8")
        except Exception as e:
            logger.warning(f"LearnedRatesRegistry: Failed to save formulas: {e}")

    def register_learned_rate(
        self,
        currency: str,
        period: str,
        divisor_to_day: float,
        eur_rate: float,
        symbol: str | None = None,
    ) -> None:
        """Register a new foreign currency decomposition formula and update CompensationNormalizer."""
        curr = currency.upper().strip()
        per = period.lower().strip()
        key = f"{curr}_{per}"

        self.formulas[key] = {
            "currency": curr,
            "period": per,
            "divisor_to_day": divisor_to_day,
            "eur_rate": eur_rate,
        }
        self.save_formulas()

        # Update CompensationNormalizer currency exchange table
        symbols = [curr.lower()]
        if symbol:
            symbols.append(symbol)
        self.normalizer.register_currency(code=curr, symbols=symbols, eur_rate=eur_rate)
        logger.info(f"LearnedRatesRegistry: Evolved rate formula for {key} (divisor={divisor_to_day}, eur_rate={eur_rate})")

    def calculate_daily_rate_eur(self, amount: float, currency: str, period: str) -> float:
        """Convert any foreign currency and period into standardized daily EUR rate."""
        curr = currency.upper().strip()
        per = period.lower().strip()
        key = f"{curr}_{per}"

        formula = self.formulas.get(key)
        if formula:
            divisor = float(formula.get("divisor_to_day", 1.0))
            eur_rate = float(formula.get("eur_rate", 1.0))
            daily_local = amount / divisor if divisor > 0 else amount
            return daily_local * eur_rate

        # Default standard fallbacks
        eur_rate = float(self.normalizer.RATES_TO_EUR.get(curr, 1.0))
        if per in ["hr", "hour", "h"]:
            return amount * 8.0 * eur_rate
        elif per in ["month", "mês", "mes"]:
            return (amount / 20.0) * eur_rate
        elif per in ["year", "annum", "ano"]:
            return (amount / 218.0) * eur_rate

        return amount * eur_rate
