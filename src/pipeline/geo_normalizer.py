"""Geographic Normalizer & Administrative District Suffix Stripper.

Adapted from DACH-data-job-market and generalized for multi-region radar operations.
Standardizes messy city locations, strips administrative and district noise
(e.g., '(kreis)', '-umgebung', 'am main', 'im breisgau', 'region hannover'),
folds umlauts, and maps locations to canonical city, country, and radar regions.

Zero external dependencies (pure Python standard library: re, json, pathlib).
Fully self-evolving: supports runtime registration of new city aliases and persistence.
"""

import json
import logging
import re
from pathlib import Path
from typing import NamedTuple

from src.config import DATA_DIR

logger = logging.getLogger(__name__)


class GeoResult(NamedTuple):
    city: str
    country: str
    region: str
    raw_location: str
    is_remote: bool


class GeoNormalizer:
    """Normalizes and canonicalizes geographic locations and administrative districts."""

    DEFAULT_GEO_PATH = DATA_DIR / "geo_registry.json"

    # Common German/Austrian/Swiss administrative suffix patterns
    SUFFIX_PATTERNS = [
        re.compile(r"\s*\([^)]*\)\s*$", re.I),  # e.g., " (Kreis)", " (Bezirk)", " (Stadt)"
        re.compile(r"[-\s](umgebung|umland|land|stadt)$", re.I),  # "graz-umgebung", "linz-land"
        re.compile(r"^(region|regionalverband)\s+", re.I),  # "region hannover"
        re.compile(r"(\s+im\s+breisgau|-mittelland)$", re.I),  # "freiburg im breisgau", "bern-mittelland"
        re.compile(r"\s+am\s+main$", re.I),  # "frankfurt am main"
        re.compile(r"\s+a\.?d\.?\s+donau$", re.I),  # "ulm a.d. donau"
        re.compile(r"\s+an\s+der\s+ruhr$", re.I),  # "mülheim an der ruhr"
    ]

    # Pre-seeded canonical city mappings
    BASE_CITIES: dict[str, dict[str, str]] = {
        # Switzerland
        "zurich": {"canonical": "Zurich", "country": "Switzerland", "region": "switzerland"},
        "zuerich": {"canonical": "Zurich", "country": "Switzerland", "region": "switzerland"},
        "zürich": {"canonical": "Zurich", "country": "Switzerland", "region": "switzerland"},
        "geneva": {"canonical": "Geneva", "country": "Switzerland", "region": "switzerland"},
        "geneve": {"canonical": "Geneva", "country": "Switzerland", "region": "switzerland"},
        "genève": {"canonical": "Geneva", "country": "Switzerland", "region": "switzerland"},
        "genf": {"canonical": "Geneva", "country": "Switzerland", "region": "switzerland"},
        "basel": {"canonical": "Basel", "country": "Switzerland", "region": "switzerland"},
        "basel-stadt": {"canonical": "Basel", "country": "Switzerland", "region": "switzerland"},
        "basel-landschaft": {"canonical": "Basel", "country": "Switzerland", "region": "switzerland"},
        "bern": {"canonical": "Bern", "country": "Switzerland", "region": "switzerland"},
        "berne": {"canonical": "Bern", "country": "Switzerland", "region": "switzerland"},
        "lausanne": {"canonical": "Lausanne", "country": "Switzerland", "region": "switzerland"},
        "zug": {"canonical": "Zug", "country": "Switzerland", "region": "switzerland"},
        "lucerne": {"canonical": "Lucerne", "country": "Switzerland", "region": "switzerland"},
        "luzern": {"canonical": "Lucerne", "country": "Switzerland", "region": "switzerland"},
        "nyon": {"canonical": "Nyon", "country": "Switzerland", "region": "switzerland"},
        "st gallen": {"canonical": "St. Gallen", "country": "Switzerland", "region": "switzerland"},
        "st. gallen": {"canonical": "St. Gallen", "country": "Switzerland", "region": "switzerland"},

        # Germany
        "berlin": {"canonical": "Berlin", "country": "Germany", "region": "europe_uk"},
        "munich": {"canonical": "Munich", "country": "Germany", "region": "europe_uk"},
        "muenchen": {"canonical": "Munich", "country": "Germany", "region": "europe_uk"},
        "münchen": {"canonical": "Munich", "country": "Germany", "region": "europe_uk"},
        "frankfurt": {"canonical": "Frankfurt", "country": "Germany", "region": "europe_uk"},
        "hamburg": {"canonical": "Hamburg", "country": "Germany", "region": "europe_uk"},
        "cologne": {"canonical": "Cologne", "country": "Germany", "region": "europe_uk"},
        "koeln": {"canonical": "Cologne", "country": "Germany", "region": "europe_uk"},
        "köln": {"canonical": "Cologne", "country": "Germany", "region": "europe_uk"},
        "stuttgart": {"canonical": "Stuttgart", "country": "Germany", "region": "europe_uk"},
        "dusseldorf": {"canonical": "Dusseldorf", "country": "Germany", "region": "europe_uk"},
        "duesseldorf": {"canonical": "Dusseldorf", "country": "Germany", "region": "europe_uk"},
        "düsseldorf": {"canonical": "Dusseldorf", "country": "Germany", "region": "europe_uk"},
        "hannover": {"canonical": "Hannover", "country": "Germany", "region": "europe_uk"},
        "nuremberg": {"canonical": "Nuremberg", "country": "Germany", "region": "europe_uk"},
        "nuernberg": {"canonical": "Nuremberg", "country": "Germany", "region": "europe_uk"},
        "nürnberg": {"canonical": "Nuremberg", "country": "Germany", "region": "europe_uk"},
        "leipzig": {"canonical": "Leipzig", "country": "Germany", "region": "europe_uk"},
        "dresden": {"canonical": "Dresden", "country": "Germany", "region": "europe_uk"},
        "bremen": {"canonical": "Bremen", "country": "Germany", "region": "europe_uk"},
        "freiburg": {"canonical": "Freiburg", "country": "Germany", "region": "europe_uk"},

        # Austria
        "vienna": {"canonical": "Vienna", "country": "Austria", "region": "europe_uk"},
        "wien": {"canonical": "Vienna", "country": "Austria", "region": "europe_uk"},
        "graz": {"canonical": "Graz", "country": "Austria", "region": "europe_uk"},
        "linz": {"canonical": "Linz", "country": "Austria", "region": "europe_uk"},
        "salzburg": {"canonical": "Salzburg", "country": "Austria", "region": "europe_uk"},
        "innsbruck": {"canonical": "Innsbruck", "country": "Austria", "region": "europe_uk"},

        # UK & Europe
        "london": {"canonical": "London", "country": "United Kingdom", "region": "europe_uk"},
        "manchester": {"canonical": "Manchester", "country": "United Kingdom", "region": "europe_uk"},
        "birmingham": {"canonical": "Birmingham", "country": "United Kingdom", "region": "europe_uk"},
        "edinburgh": {"canonical": "Edinburgh", "country": "United Kingdom", "region": "europe_uk"},
        "bristol": {"canonical": "Bristol", "country": "United Kingdom", "region": "europe_uk"},
        "paris": {"canonical": "Paris", "country": "France", "region": "europe_uk"},
        "amsterdam": {"canonical": "Amsterdam", "country": "Netherlands", "region": "europe_uk"},
        "dublin": {"canonical": "Dublin", "country": "Ireland", "region": "europe_uk"},

        # GCC / MENA
        "dubai": {"canonical": "Dubai", "country": "UAE", "region": "gcc_mena"},
        "abu dhabi": {"canonical": "Abu Dhabi", "country": "UAE", "region": "gcc_mena"},
        "riyadh": {"canonical": "Riyadh", "country": "Saudi Arabia", "region": "gcc_mena"},
        "doha": {"canonical": "Doha", "country": "Qatar", "region": "gcc_mena"},

        # Global
        "singapore": {"canonical": "Singapore", "country": "Singapore", "region": "global"},
        "taipei": {"canonical": "Taipei", "country": "Taiwan", "region": "global"},
        "hsinchu": {"canonical": "Hsinchu", "country": "Taiwan", "region": "global"},
        "sao paulo": {"canonical": "São Paulo", "country": "Brazil", "region": "global"},
        "são paulo": {"canonical": "São Paulo", "country": "Brazil", "region": "global"},
        "rio de janeiro": {"canonical": "Rio de Janeiro", "country": "Brazil", "region": "global"},
    }

    def __init__(self, registry_path: Path | str | None = None):
        self.registry_path = Path(registry_path or self.DEFAULT_GEO_PATH)
        self.cities = dict(self.BASE_CITIES)
        self._load_dynamic_registry()

    @staticmethod
    def fold_german(text: str) -> str:
        """Fold German umlauts and clean whitespace."""
        res = text.lower().strip()
        replacements = [("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")]
        for char, rep in replacements:
            res = res.replace(char, rep)
        return res

    def _load_dynamic_registry(self) -> None:
        if self.registry_path.exists():
            try:
                with open(self.registry_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for k, v in data.items():
                        self.cities[k.lower().strip()] = v
            except Exception as e:
                logger.warning(f"Could not load dynamic geo registry from {self.registry_path}: {e}")

    def save_registry(self) -> None:
        try:
            self.registry_path.parent.mkdir(parents=True, exist_ok=True)
            # Only save entries that differ from BASE_CITIES
            data = {k: v for k, v in self.cities.items() if k not in self.BASE_CITIES}
            with open(self.registry_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to persist dynamic geo registry: {e}")

    def register_city_alias(self, alias: str, canonical_city: str, country: str, region: str = "global") -> None:
        """Dynamically learn and register a new city alias at runtime."""
        key = alias.lower().strip()
        self.cities[key] = {
            "canonical": canonical_city.strip(),
            "country": country.strip(),
            "region": region.strip(),
        }
        self.save_registry()
        logger.info(f"GeoNormalizer: Dynamically learned city alias '{key}' -> {canonical_city}, {country}")

    def strip_suffixes(self, text: str) -> str:
        """Strip administrative district suffixes like '(Kreis)', '-umgebung', 'am Main'."""
        cleaned = text.strip()
        for rx in self.SUFFIX_PATTERNS:
            cleaned = rx.sub("", cleaned).strip()
        return cleaned

    def normalize(self, raw_location: str) -> GeoResult:
        """Normalize unstructured location string into canonical city, country, and region."""
        if not raw_location or not raw_location.strip():
            return GeoResult(city="Remote", country="Worldwide", region="global", raw_location="", is_remote=True)

        raw = raw_location.strip()
        is_remote = bool(re.search(r"\b(remote|worldwide|anywhere|home[\s\-]office|t[eé]l[eé]travail)\b", raw, re.I))

        # Check segments separated by comma, slash, or dash
        segments = [s.strip() for s in re.split(r"[,/|;]", raw) if s.strip()]

        for seg in segments:
            # Strip administrative suffixes first
            stripped = self.strip_suffixes(seg)
            seg_folded = self.fold_german(stripped)

            # Direct lookup in registry
            if seg_folded in self.cities:
                info = self.cities[seg_folded]
                return GeoResult(
                    city=info["canonical"],
                    country=info["country"],
                    region=info["region"],
                    raw_location=raw,
                    is_remote=is_remote,
                )

            # Check individual tokens
            tokens = [t.strip() for t in seg_folded.split() if len(t.strip()) > 2]
            for t in tokens:
                if t in self.cities:
                    info = self.cities[t]
                    return GeoResult(
                        city=info["canonical"],
                        country=info["country"],
                        region=info["region"],
                        raw_location=raw,
                        is_remote=is_remote,
                    )

        # Fallback country/region heuristics if city wasn't directly matched
        low = raw.lower()
        if any(k in low for k in ["switzerland", "suisse", "schweiz", "chf"]):
            return GeoResult(city="Switzerland", country="Switzerland", region="switzerland", raw_location=raw, is_remote=is_remote)
        elif any(k in low for k in ["germany", "deutschland", "berlin", "münchen"]):
            return GeoResult(city="Germany", country="Germany", region="europe_uk", raw_location=raw, is_remote=is_remote)
        elif any(k in low for k in ["austria", "österreich", "oesterreich", "wien"]):
            return GeoResult(city="Austria", country="Austria", region="europe_uk", raw_location=raw, is_remote=is_remote)
        elif any(k in low for k in ["united kingdom", "uk", "england", "london"]):
            return GeoResult(city="United Kingdom", country="United Kingdom", region="europe_uk", raw_location=raw, is_remote=is_remote)
        elif any(k in low for k in ["uae", "dubai", "emirates", "saudi", "riyadh", "qatar"]):
            return GeoResult(city="GCC / MENA", country="UAE / Saudi", region="gcc_mena", raw_location=raw, is_remote=is_remote)
        elif any(k in low for k in ["singapore", "taiwan", "brazil"]):
            return GeoResult(city=segments[0] if segments else "Global", country="International", region="global", raw_location=raw, is_remote=is_remote)

        fallback_city = self.strip_suffixes(segments[0]) if segments else (raw if len(raw) < 30 else "Remote")
        return GeoResult(
            city=fallback_city.title(),
            country="International",
            region="global" if is_remote else "europe_uk",
            raw_location=raw,
            is_remote=is_remote,
        )


# Global default instance
_default_geo_normalizer = GeoNormalizer()


def normalize_geo(raw_location: str) -> GeoResult:
    """Convenience module function for geo normalization."""
    return _default_geo_normalizer.normalize(raw_location)
