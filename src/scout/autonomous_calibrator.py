"""Autonomous Calibrator & Ecosystem Evolution Engine.

Orchestrates the dynamic calibration of all platform subsystems upon discovery
of a new regional market or candidate onboarding:
1. Gater: Registers localized contract keywords, junior/student exclusions, speculative filters, and agencies.
2. GeoNormalizer: Registers canonical cities, administrative hubs, and district aliases.
3. AdzunaConnector: Dynamically activates the country ISO and registers localized search queries.
4. Normalizer: Registers the local currency symbol and EUR exchange rate.
5. SkillsTaxonomy: Registers regional regulatory frameworks (e.g. LGPD, BACEN, MAS TRM, FINMA).
6. MarketKnowledgeRegistry: Persists macroeconomic and legal benchmarks.
"""

import logging
from datetime import datetime, timezone
from typing import Any

from src.connectors.dach_adzuna import AdzunaConnector
from src.models.user_profile import UserProfile
from src.pipeline.gater import Gater
from src.pipeline.geo_normalizer import GeoNormalizer
from src.pipeline.normalizer import CompensationNormalizer
from src.pipeline.skills_taxonomy import SkillsTaxonomyRegistry
from src.scout.regional_scout import RegionalMarketBlueprint, RegionalMarketScout

logger = logging.getLogger(__name__)


class AutonomousCalibrator:
    """Dynamically calibrates and mutates all platform sub-engines to support any global market."""

    def __init__(
        self,
        gater: Gater | None = None,
        geo_normalizer: GeoNormalizer | None = None,
        adzuna_connector: AdzunaConnector | None = None,
        normalizer: CompensationNormalizer | None = None,
        skills_registry: SkillsTaxonomyRegistry | None = None,
        market_registry: Any | None = None,
    ):
        from src.pipeline.market_scout import MarketKnowledgeRegistry

        self.gater = gater or Gater()
        self.geo_normalizer = geo_normalizer or GeoNormalizer()
        self.adzuna_connector = adzuna_connector or AdzunaConnector()
        self.normalizer = normalizer or CompensationNormalizer()
        self.skills_registry = skills_registry or SkillsTaxonomyRegistry()
        self.market_registry = market_registry or MarketKnowledgeRegistry()

    def calibrate(self, blueprint: RegionalMarketBlueprint) -> dict[str, Any]:
        """Apply the blueprint across all platform subsystems, expanding operational boundaries."""
        logger.info(f"AutonomousCalibrator: Initiating system-wide evolution for {blueprint.country_name} ({blueprint.country_iso.upper()})...")

        counts = {
            "contract_patterns": 0,
            "junior_exclusions": 0,
            "invalid_patterns": 0,
            "agency_patterns": 0,
            "cities_registered": 0,
            "regulatory_skills": 0,
            "adzuna_activated": False,
        }

        # 1. Gater: Contract patterns
        for p in blueprint.contract_patterns:
            self.gater.register_contract_pattern(p)
            counts["contract_patterns"] += 1

        # 2. Gater: Junior & student program exclusions
        for p in blueprint.junior_exclusions:
            self.gater.register_junior_exclusion(p)
            counts["junior_exclusions"] += 1

        # 3. Gater: Speculative / talent pool patterns
        for p in blueprint.invalid_speculative_patterns:
            self.gater.register_invalid_pattern(p)
            counts["invalid_patterns"] += 1

        # 4. Gater: Intermediary & recruitment agencies
        for pattern, name in blueprint.agency_patterns:
            self.gater.register_agency_pattern(pattern, name)
            counts["agency_patterns"] += 1

        # 5. GeoNormalizer: Cities and hub aliases
        for city_info in blueprint.canonical_cities:
            self.geo_normalizer.register_city_alias(
                alias=city_info["alias"],
                canonical_city=city_info["canonical"],
                country=city_info["country"],
                region=city_info.get("region", blueprint.default_radar_region),
            )
            counts["cities_registered"] += 1

        # 6. Adzuna Multi-Country Aggregator Expansion
        if blueprint.adzuna_supported:
            self.adzuna_connector.add_target_country(blueprint.country_iso)
            for role_query in blueprint.localized_role_queries:
                self.adzuna_connector.add_search_role(role_query)
            counts["adzuna_activated"] = True
            logger.info(f"AutonomousCalibrator: Activated Adzuna API coverage for country code '{blueprint.country_iso}'")

        # 7. Compensation Normalizer: Currency & rate registration
        if blueprint.currency and blueprint.currency != "EUR":
            self.normalizer.register_currency(
                code=blueprint.currency,
                symbols=[blueprint.currency_symbol, blueprint.currency.lower()],
                eur_rate=blueprint.eur_rate,
            )

        # 8. Skills Taxonomy: Regional regulatory frameworks
        for reg in blueprint.regulatory_frameworks:
            reg_key = reg.lower().replace(" ", "_")
            self.skills_registry.register_skill(
                skill_name=reg_key,
                category="regulatory",
                aliases=[r"\b" + re_escape(reg) + r"\b"],
            )
            counts["regulatory_skills"] += 1

        # 9. Market Knowledge Registry
        market_payload = {
            "country": blueprint.country_name,
            "currency": blueprint.currency,
            "currency_symbol": blueprint.currency_symbol,
            "eur_rate": blueprint.eur_rate,
            "regulatory_anchors": blueprint.regulatory_frameworks,
            "primary_hubs": [c["canonical"] for c in blueprint.canonical_cities[:4]],
            "adzuna_supported": blueprint.adzuna_supported,
        }
        self.market_registry.register_market(blueprint.country_code, market_payload)

        report = {
            "status": "success",
            "country_name": blueprint.country_name,
            "country_iso": blueprint.country_iso,
            "adzuna_enabled": counts["adzuna_activated"],
            "counts": counts,
            "calibrated_at": datetime.now(timezone.utc).isoformat(),
        }
        logger.info(f"AutonomousCalibrator: Evolution complete for {blueprint.country_name}. Report: {report}")
        return report

    def calibrate_for_user(self, profile: UserProfile) -> dict[str, Any]:
        """Automatically detect candidate's target jurisdiction and calibrate platform systems."""
        loc = (profile.location or "").lower()
        regions = [r.lower() for r in profile.preferred_regions]
        combined = f"{loc} {' '.join(regions)}"

        # Query regional scout
        blueprint = RegionalMarketScout.scout_region(country_query=combined, domain=profile.headline)
        return self.calibrate(blueprint)


def re_escape(text: str) -> str:
    """Helper to safely escape regex special characters in dynamic strings."""
    import re
    return re.escape(text)
