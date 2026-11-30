"""Candidate-Driven Search Dork Synthesizer and Opportunity Sourcing Engine.

Autonomously constructs high-precision search dorks combining the candidate's professional DNA,
target jurisdiction B2B modalities, and direct ATS hosting domains (Lever, Greenhouse, Ashby).
Enables automated discovery of live enterprise contracting opportunities across 150+ countries.
"""

from typing import ClassVar
from pydantic import BaseModel, Field

from src.models.user_profile import UserProfile
from src.scout.regional_scout import RegionalMarketScout


class SearchDork(BaseModel):
    """Structured search dork targeted for a specific candidate archetype and market."""

    dork_id: str
    category: str  # ats_direct, enterprise_b2b, advisory_retained
    country: str
    query_string: str
    target_domains: list[str] = Field(default_factory=list)
    description: str = ""


class DorkSynthesizer:
    """Generates localized, high-yield search dorks tailored to any candidate profile."""

    ATS_TARGET_DOMAINS: ClassVar[list[str]] = [
        "jobs.lever.co",
        "boards.greenhouse.io",
        "jobs.ashbyhq.com",
        "apply.workable.com",
    ]

    B2B_TERMS_BY_REGION: ClassVar[dict[str, list[str]]] = {
        "europe_uk": ["contract", "outside ir35", "freelance", "day rate", "daily rate"],
        "switzerland": ["contract", "freelance", "tagessatz", "chf / day", "tjm"],
        "gcc_mena": ["contract", "consulting", "consultant", "retainer", "interim"],
        "brazil": ["pj", "pessoa jurídica", "prestador de serviços", "contrato pj"],
        "global": ["contract", "freelance", "b2b", "interim", "fractional"],
    }

    @classmethod
    def synthesize_dorks_for_profile(
        cls,
        profile: UserProfile,
        target_country: str | None = None,
        limit_per_category: int = 3,
    ) -> list[SearchDork]:
        """Synthesize candidate-specific search dorks for target country or preferred regions."""
        resolved_country = target_country or (profile.preferred_regions[0] if profile.preferred_regions else "global")
        blueprint = RegionalMarketScout.scout_region(country_query=resolved_country, domain=profile.headline)

        dorks: list[SearchDork] = []

        # Extract primary roles and competencies
        roles: list[str] = [profile.headline]
        for p_data in profile.target_personas.values():
            if p_data.title not in roles:
                roles.append(p_data.title)

        top_skills = profile.core_competencies[:5] if profile.core_competencies else ["Architecture", "Engineering"]
        skills_clause = " OR ".join(f'"{s}"' for s in top_skills[:3])

        # Local B2B terms from blueprint or defaults
        local_terms = [re_clean(p) for p in blueprint.contract_patterns[:4]] if blueprint.contract_patterns else cls.B2B_TERMS_BY_REGION.get("global", ["contract"])
        terms_clause = " OR ".join(f'"{t}"' for t in local_terms)

        # 1. ATS Direct Dorks (High yield, zero anti-bot friction)
        ats_domains_str = " OR ".join(f"site:{d}" for d in cls.ATS_TARGET_DOMAINS)
        for i, role in enumerate(roles[:limit_per_category]):
            query = f'({ats_domains_str}) ({terms_clause}) "{role}" "{blueprint.country_name}"'
            dorks.append(
                SearchDork(
                    dork_id=f"dork_ats_{blueprint.country_code}_{i+1}",
                    category="ats_direct",
                    country=blueprint.country_name,
                    query_string=query,
                    target_domains=cls.ATS_TARGET_DOMAINS,
                    description=f"Direct ATS job board search for {role} contracts in {blueprint.country_name}",
                )
            )

        # 2. Enterprise B2B Executive Dorks (Targeting company career portals)
        negative_exclusions = "-intern -internship -junior -estágio -trainee -entry-level"
        for i, role in enumerate(roles[:limit_per_category]):
            query = f'intitle:("{role}") ({terms_clause}) ({skills_clause}) "{blueprint.country_name}" {negative_exclusions}'
            dorks.append(
                SearchDork(
                    dork_id=f"dork_ent_{blueprint.country_code}_{i+1}",
                    category="enterprise_b2b",
                    country=blueprint.country_name,
                    query_string=query,
                    target_domains=[],
                    description=f"Enterprise B2B contractor search for {role} in {blueprint.country_name}",
                )
            )

        # 3. Advisory & Fractional Dorks
        for i, role in enumerate(roles[:limit_per_category]):
            query = f'("interim" OR "fractional" OR "advisor" OR "retained consultant") "{role}" "{blueprint.country_name}"'
            dorks.append(
                SearchDork(
                    dork_id=f"dork_adv_{blueprint.country_code}_{i+1}",
                    category="advisory_retained",
                    country=blueprint.country_name,
                    query_string=query,
                    target_domains=[],
                    description=f"Retained advisory and fractional leadership search for {role} in {blueprint.country_name}",
                )
            )

        return dorks


def re_clean(pattern: str) -> str:
    """Strip regex escapes to get clean human search keywords."""
    cleaned = pattern.replace(r"\b", "").replace(r"\s*", " ").replace("\\", "")
    return cleaned.strip()
