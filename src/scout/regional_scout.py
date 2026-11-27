"""Regional Market Scout & Structured Jurisdiction Discovery Engine.

Autonomously analyzes any requested country or geography to synthesize a complete
RegionalMarketBlueprint covering:
- Local contract/B2B terminology (e.g., PJ in Brazil, 承攬/約聘 in Taiwan, Gyomu Ittaku in Japan, Outside IR35 in UK)
- Local junior, student, and entry-level exclusion terms (e.g., estágio/jovem aprendiz, 實習生/工讀生)
- Speculative & corrupt listing patterns (e.g., banco de talentos, candidatura espontânea)
- Dominant recruitment agencies & intermediaries (e.g., Michael Page Brasil, Adecco Taiwan, Recruit Holdings)
- Canonical tech hubs & administrative districts
- Adzuna API country ISO availability
- Local currency & conversion rates
"""

import json
import logging
import re
from typing import Any
from pydantic import BaseModel, Field

from src.config import settings

logger = logging.getLogger(__name__)


class RegionalMarketBlueprint(BaseModel):
    """Structured operational blueprint for a newly discovered regional market."""

    country_code: str
    country_iso: str
    country_name: str
    currency: str = "EUR"
    currency_symbol: str = "€"
    eur_rate: float = 1.0
    default_radar_region: str = "global"  # switzerland, europe_uk, gcc_mena, global
    contract_patterns: list[str] = Field(default_factory=list)
    junior_exclusions: list[str] = Field(default_factory=list)
    invalid_speculative_patterns: list[str] = Field(default_factory=list)
    agency_patterns: list[tuple[str, str]] = Field(default_factory=list)
    canonical_cities: list[dict[str, str]] = Field(default_factory=list)
    adzuna_supported: bool = False
    localized_role_queries: list[str] = Field(default_factory=list)
    regulatory_frameworks: list[str] = Field(default_factory=list)


class RegionalMarketScout:
    """Discovers, synthesizes, and outputs operational blueprints for any target geography."""

    # Official countries supported by the Adzuna API
    ADZUNA_SUPPORTED_ISOS = {
        "gb", "us", "at", "au", "br", "ca", "de", "fr",
        "in", "it", "nl", "nz", "pl", "ru", "sg", "za"
    }

    # Pre-calibrated blueprints for top global contracting regions
    CURATED_BLUEPRINTS: dict[str, dict[str, Any]] = {
        "brazil": {
            "country_code": "brazil",
            "country_iso": "br",
            "country_name": "Brazil",
            "currency": "BRL",
            "currency_symbol": "R$",
            "eur_rate": 0.16,
            "default_radar_region": "global",
            "contract_patterns": [
                r"\bpj\b",
                r"\bpessoa\s*jur[íi]dica\b",
                r"\bprestador\s*de\s*servi[çc]os?\b",
                r"\bcontrato\s*pj\b",
                r"\bconsultoria\s*aut[ôo]noma\b",
            ],
            "junior_exclusions": [
                r"\best[áa]gio\b",
                r"\bestagi[áa]rio\b",
                r"\btrainee\b",
                r"\bjovem\s*aprendiz\b",
                r"\bassistente\b",
                r"\bj[úu]nior\b",
            ],
            "invalid_speculative_patterns": [
                r"\bbanco\s*de\s*talentos\b",
                r"\bcandidatura\s*espont[âa]nea\b",
                r"\btalent\s*pool\b",
            ],
            "agency_patterns": [
                (r"\bmichael\s*page\s*(?:brasil|brazil)?\b", "Michael Page Brasil"),
                (r"\brobert\s*half\s*(?:brasil|brazil)?\b", "Robert Half Brasil"),
                (r"\brandstad\s*brasil\b", "Randstad Brasil"),
                (r"\bgupy\b", "Gupy Staffing"),
                (r"\bhays\s*brasil\b", "Hays Brasil"),
            ],
            "canonical_cities": [
                {"alias": "são paulo", "canonical": "São Paulo", "country": "Brazil", "region": "global"},
                {"alias": "sao paulo", "canonical": "São Paulo", "country": "Brazil", "region": "global"},
                {"alias": "sampa", "canonical": "São Paulo", "country": "Brazil", "region": "global"},
                {"alias": "rio de janeiro", "canonical": "Rio de Janeiro", "country": "Brazil", "region": "global"},
                {"alias": "rio", "canonical": "Rio de Janeiro", "country": "Brazil", "region": "global"},
                {"alias": "belo horizonte", "canonical": "Belo Horizonte", "country": "Brazil", "region": "global"},
                {"alias": "curitiba", "canonical": "Curitiba", "country": "Brazil", "region": "global"},
                {"alias": "brasília", "canonical": "Brasília", "country": "Brazil", "region": "global"},
            ],
            "adzuna_supported": True,
            "localized_role_queries": [
                "data engineer PJ",
                "arquiteto cloud PJ",
                "auditor sox PJ",
                "consultor ti PJ",
            ],
            "regulatory_frameworks": [
                "LGPD",
                "BACEN Resolução 4893",
                "CVM Compliance",
                "SOX 404 Brasil",
            ],
        },
        "taiwan": {
            "country_code": "taiwan",
            "country_iso": "tw",
            "country_name": "Taiwan",
            "currency": "TWD",
            "currency_symbol": "NT$",
            "eur_rate": 0.029,
            "default_radar_region": "global",
            "contract_patterns": [
                r"\b承攬\b",
                r"\b約聘\b",
                r"\b外包\b",
                r"\b顧問\b",
                r"\bcontractor\b",
                r"\bfreelance\b",
                r"\bconsulting\b",
            ],
            "junior_exclusions": [
                r"\b實習生?\b",
                r"\b工讀生?\b",
                r"\b新鮮人\b",
                r"\b兼職\b",
                r"\bjunior\b",
                r"\bintern\b",
            ],
            "invalid_speculative_patterns": [
                r"\b人才庫\b",
                r"\b履歷留存\b",
                r"\btalent\s*pool\b",
            ],
            "agency_patterns": [
                (r"\badecco\s*(?:taiwan|藝珂)?\b", "Adecco Taiwan"),
                (r"\bmanpower(?:group)?\s*(?:taiwan|萬寶華)?\b", "Manpower Taiwan"),
                (r"\brobert\s*walters\s*taiwan\b", "Robert Walters Taiwan"),
                (r"\bmichael\s*page\s*taiwan\b", "Michael Page Taiwan"),
            ],
            "canonical_cities": [
                {"alias": "taipei", "canonical": "Taipei", "country": "Taiwan", "region": "global"},
                {"alias": "taipei city", "canonical": "Taipei", "country": "Taiwan", "region": "global"},
                {"alias": "hsinchu", "canonical": "Hsinchu", "country": "Taiwan", "region": "global"},
                {"alias": "hsinchu science park", "canonical": "Hsinchu", "country": "Taiwan", "region": "global"},
                {"alias": "taichung", "canonical": "Taichung", "country": "Taiwan", "region": "global"},
                {"alias": "tainan", "canonical": "Tainan", "country": "Taiwan", "region": "global"},
                {"alias": "kaohsiung", "canonical": "Kaohsiung", "country": "Taiwan", "region": "global"},
            ],
            "adzuna_supported": False,
            "localized_role_queries": [
                "firmware engineer 承攬",
                "semiconductor architect 約聘",
                "cloud architect contractor",
            ],
            "regulatory_frameworks": [
                "Taiwan PDPA",
                "FSC Cyber Guidelines",
                "ISO 27001 Taiwan",
            ],
        },
        "singapore": {
            "country_code": "singapore",
            "country_iso": "sg",
            "country_name": "Singapore",
            "currency": "SGD",
            "currency_symbol": "S$",
            "eur_rate": 0.70,
            "default_radar_region": "global",
            "contract_patterns": [
                r"\bcontractor\b",
                r"\bfractional\b",
                r"\binterim\b",
                r"\bday\s*rate\b",
                r"\bdaily\s*rate\b",
                r"\bpte\s*ltd\b",
                r"\bsole\s*prop\b",
            ],
            "junior_exclusions": [
                r"\bintern\b",
                r"\binternship\b",
                r"\bgraduate\s*trainee\b",
                r"\bentry[\s\-]level\b",
                r"\bjunior\b",
            ],
            "invalid_speculative_patterns": [
                r"\btalent\s*network\b",
                r"\btalent\s*pool\b",
                r"\bexpression\s*of\s*interest\b",
            ],
            "agency_patterns": [
                (r"\bhays\s*singapore\b", "Hays Singapore"),
                (r"\bmichael\s*page\s*singapore\b", "Michael Page Singapore"),
                (r"\brobert\s*half\s*singapore\b", "Robert Half Singapore"),
                (r"\bethos\s*beathchapman\b", "Ethos BeathChapman"),
            ],
            "canonical_cities": [
                {"alias": "singapore", "canonical": "Singapore", "country": "Singapore", "region": "global"},
                {"alias": "marina bay", "canonical": "Singapore", "country": "Singapore", "region": "global"},
                {"alias": "raffles place", "canonical": "Singapore", "country": "Singapore", "region": "global"},
                {"alias": "one-north", "canonical": "Singapore", "country": "Singapore", "region": "global"},
            ],
            "adzuna_supported": True,
            "localized_role_queries": [
                "contract cloud security architect",
                "fractional ciso singapore",
                "interim delivery lead sg",
            ],
            "regulatory_frameworks": [
                "MAS TRM",
                "Singapore Cybersecurity Act",
                "PDPA Singapore",
            ],
        },
    }

    @classmethod
    def scout_region(cls, country_query: str, domain: str = "") -> RegionalMarketBlueprint:
        """Analyze and synthesize an operational blueprint for any requested country or region."""
        q = country_query.lower().strip()

        # 1. Match curated knowledge base first
        for key, blueprint_dict in cls.CURATED_BLUEPRINTS.items():
            if key in q or blueprint_dict["country_name"].lower() in q or blueprint_dict["country_iso"] == q:
                return RegionalMarketBlueprint(**blueprint_dict)

        # 2. Dynamic synthesis via Gemini LLM if API key is present
        if settings.gemini_api_key:
            try:
                from google import genai
                client = genai.Client(api_key=settings.gemini_api_key)
                prompt = f"""
You are an expert international B2B contracting market researcher and legal analyst.
Analyze the executive contracting & freelance talent market for:
Country/Region: {country_query}
Domain: {domain or 'Technology, Audit & Strategy Consulting'}

Return a JSON object conforming to this exact structure:
{{
  "country_code": "lowercase slug (e.g. south_africa, japan, norway)",
  "country_iso": "ISO 2-letter country code in lowercase (e.g. za, jp, no)",
  "country_name": "Official Country Name",
  "currency": "ISO 3-letter currency code (e.g. ZAR, JPY, NOK)",
  "currency_symbol": "Symbol (e.g. R, ¥, kr)",
  "eur_rate": <float rate to 1 EUR>,
  "default_radar_region": "global",
  "contract_patterns": ["regex pattern strings for B2B contract modalities in local language and English"],
  "junior_exclusions": ["regex pattern strings for student, intern, entry-level in local language"],
  "invalid_speculative_patterns": ["regex patterns for talent pool / spontaneous application in local language"],
  "agency_patterns": [["regex_pattern", "Agency Name"]],
  "canonical_cities": [
    {{"alias": "city alias lowercase", "canonical": "City Name", "country": "Official Country Name", "region": "global"}}
  ],
  "adzuna_supported": <true if ISO is in {list(cls.ADZUNA_SUPPORTED_ISOS)} else false>,
  "localized_role_queries": ["3 localized contractor search queries"],
  "regulatory_frameworks": ["2-3 key local data privacy, central bank, or labor laws"]
}}
"""
                resp = client.models.generate_content(
                    model="gemini-1.5-flash",
                    contents=prompt,
                    config={"response_mime_type": "application/json"},
                )
                data = json.loads(resp.text)
                if data.get("country_iso"):
                    data["adzuna_supported"] = data.get("country_iso", "").lower() in cls.ADZUNA_SUPPORTED_ISOS
                    return RegionalMarketBlueprint(**data)
            except Exception as e:
                logger.warning(f"RegionalMarketScout LLM extraction failed: {e}. Utilizing fallback synthesis.")

        # 3. Dynamic heuristic synthesis fallback
        clean_name = country_query.strip().title()
        iso = clean_name[:2].lower()
        is_adzuna = iso in cls.ADZUNA_SUPPORTED_ISOS

        fallback_data = {
            "country_code": clean_name.lower().replace(" ", "_"),
            "country_iso": iso,
            "country_name": clean_name,
            "currency": "USD",
            "currency_symbol": "$",
            "eur_rate": 0.92,
            "default_radar_region": "global",
            "contract_patterns": [r"\bcontract\b", r"\bfreelance\b", r"\bb2b\b", r"\bconsultant\b"],
            "junior_exclusions": [r"\bintern\b", r"\binternship\b", r"\bentry[\s\-]level\b", r"\bjunior\b"],
            "invalid_speculative_patterns": [r"\btalent\s*pool\b", r"\bspontaneous\s*application\b"],
            "agency_patterns": [
                (r"\b(michael\s*page|page\s*personnel)\b", "Michael Page"),
                (r"\bhays\b", "Hays"),
                (r"\brandstad\b", "Randstad"),
            ],
            "canonical_cities": [
                {"alias": clean_name.lower(), "canonical": clean_name, "country": clean_name, "region": "global"}
            ],
            "adzuna_supported": is_adzuna,
            "localized_role_queries": [
                f"contract cloud engineer {clean_name}",
                f"freelance data architect {clean_name}",
            ],
            "regulatory_frameworks": [f"{clean_name} Data Protection", "B2B Commercial Code"],
        }
        return RegionalMarketBlueprint(**fallback_data)
