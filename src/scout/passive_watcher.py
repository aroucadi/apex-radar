"""In-Flight Autonomous Audit Watcher ('Scout-on-Scrape').

Passively analyzes ingested raw posting streams on every sync cycle to detect
newly emerging staffing agencies, recruitment intermediaries, and unrecognized
municipalities or district aliases, automatically mutating system registries
without human intervention.
"""

import logging
import re
from typing import Any

from src.models.lead import RawPosting
from src.pipeline.gater import Gater
from src.pipeline.geo_normalizer import GeoNormalizer

logger = logging.getLogger(__name__)


class PassiveAuditWatcher:
    """Monitors raw ingestion feeds to discover emerging agencies and new geographic hubs."""

    AGENCY_LINGO_RX = re.compile(
        r"\b(our\s*client|for\s*our\s*client|im\s*auftrag\s*unseres\s*kunden|für\s*unseren\s*endkunden|"
        r"notre\s*client|pour\s*le\s*compte\s*de\s*notre\s*client|para\s*nosso\s*cliente|"
        r"on\s*behalf\s*of\s*our\s*client|mandat\s*exclusif\s*pour|client\s*confidencial|"
        r"endkunde|client\s*final)\b",
        re.I,
    )

    AGENCY_NAME_TOKENS = re.compile(
        r"\b(staffing|recruiting|recruitment|talent|headhunters?|personaldienst|consulting\s*partner|search\s*partners)\b",
        re.I,
    )

    def __init__(self, gater: Gater | None = None, geo_normalizer: GeoNormalizer | None = None):
        self.gater = gater or Gater()
        self.geo_normalizer = geo_normalizer or GeoNormalizer()

    def audit_postings(self, postings: list[RawPosting]) -> dict[str, Any]:
        """Inspect a batch of newly ingested postings and dynamically learn newly emerging entities."""
        discovered_agencies = []
        discovered_cities = []

        for p in postings:
            company = p.company.strip()
            if not company or company.lower() in ["unknown", "unknown company", "confidential", "client"]:
                continue

            full_text = f"{p.title} {p.full_text}".lower()

            # 1. Agency Discovery: Check if company uses strong intermediary language or staffing naming
            is_already_agency = any(rx.search(company.lower()) for rx, _ in self.gater._compiled_agency_patterns)
            if not is_already_agency:
                has_lingo = bool(self.AGENCY_LINGO_RX.search(full_text[:600]))
                has_token = bool(self.AGENCY_NAME_TOKENS.search(company.lower()))

                if has_lingo or has_token:
                    # Autonomous registration
                    clean_pattern = r"\b" + re.escape(company.lower()) + r"\b"
                    self.gater.register_agency_pattern(clean_pattern, company)
                    discovered_agencies.append(company)
                    logger.info(f"PassiveAuditWatcher: Passively discovered emerging agency '{company}' from feed context.")

            # 2. Geographic Discovery: Check if location lacked specific city resolution
            if p.location_raw and len(p.location_raw) < 60:
                geo_res = self.geo_normalizer.normalize(p.location_raw)
                is_fallback = (
                    geo_res.country == "International"
                    or geo_res.city in ["Switzerland", "Germany", "Austria", "United Kingdom", "International", "GCC / MENA"]
                )
                if is_fallback and not geo_res.is_remote:
                    # Candidate location token
                    token = p.location_raw.split(",")[0].strip()
                    if token and len(token) > 2 and token.lower() not in self.geo_normalizer.cities:
                        country_guess = geo_res.country if geo_res.country != "International" else "Global"
                        region_guess = "global"

                        loc_low = p.location_raw.lower()
                        if any(k in loc_low for k in ["switzerland", "suisse", "schweiz", "chf"]):
                            country_guess = "Switzerland"
                            region_guess = "switzerland"
                        elif any(k in loc_low for k in ["germany", "deutschland"]):
                            country_guess = "Germany"
                            region_guess = "europe_uk"
                        elif any(k in loc_low for k in ["austria", "österreich", "oesterreich"]):
                            country_guess = "Austria"
                            region_guess = "europe_uk"

                        self.geo_normalizer.register_city_alias(
                            alias=token.lower(),
                            canonical_city=token.title(),
                            country=country_guess,
                            region=region_guess,
                        )
                        discovered_cities.append(token.title())
                        logger.info(f"PassiveAuditWatcher: Passively registered new geographic hub '{token.title()}' ({country_guess}).")

        return {
            "postings_audited": len(postings),
            "new_agencies_discovered": discovered_agencies,
            "new_cities_discovered": discovered_cities,
        }
