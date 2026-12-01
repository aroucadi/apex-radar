"""Universal DOM-Free and Layout-Agnostic Web Posting Extractor.

Extracts structured executive and engineering contract postings from any arbitrary
webpage or plain text without relying on brittle CSS selectors or site-specific scrapers.
Uses Gemini structured JSON extraction with an autonomous multi-lingual regex fallback.
"""

import hashlib
import json
import logging
import re
from datetime import datetime, timezone
from urllib.parse import urlparse

import httpx
from pydantic import BaseModel, Field

from src.config import settings
from src.models.lead import RawPosting
from src.pipeline.content_reducer import ContentReducer

logger = logging.getLogger(__name__)


class ExtractedPosting(BaseModel):
    """Normalized structured data extracted from an arbitrary webpage or text."""

    title: str = "Contract Mandate"
    company: str = "Direct Client"
    location: str = "Remote / Global"
    is_contract: bool = True
    contract_modality: str = "contract"  # contract, freelance, b2b, outside_ir35, pj, interim, permanent
    currency: str = "EUR"
    min_rate: float | None = None
    max_rate: float | None = None
    rate_period: str = "day"  # hour, day, month, year
    required_skills: list[str] = Field(default_factory=list)
    clean_description: str = ""


class UniversalURLExtractor:
    """Extracts standardized contract postings from any URL or unstructured text."""

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.gemini_api_key
        self.client = None
        if self.api_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"UniversalURLExtractor: Failed to initialize Gemini client: {e}")

    def fetch_url(self, url: str, client: httpx.Client | None = None) -> str:
        """Fetch raw HTML from target URL with standard headers."""
        headers = {
            "User-Agent": settings.user_agent,
            "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9,*/*;q=0.8",
        }
        if client:
            resp = client.get(url, headers=headers, follow_redirects=True)
            resp.raise_for_status()
            return resp.text

        with httpx.Client(timeout=settings.http_timeout_seconds, headers=headers, follow_redirects=True) as c:
            resp = c.get(url)
            resp.raise_for_status()
            return resp.text

    def extract_from_url(self, url: str, client: httpx.Client | None = None) -> RawPosting:
        """Fetch URL, reduce HTML, and extract standardized RawPosting."""
        raw_html = self.fetch_url(url, client=client)
        clean_text = ContentReducer.reduce_html(raw_html)
        return self.extract_from_text(clean_text, source_url=url)

    def extract_from_text(self, text: str, source_url: str = "") -> RawPosting:
        """Extract structured posting from clean text via Gemini or fallback."""
        extracted: ExtractedPosting | None = None

        if self.client:
            try:
                extracted = self._extract_with_gemini(text, source_url)
            except Exception as e:
                logger.warning(f"UniversalURLExtractor: Gemini extraction failed ({e}), using fallback.")

        if not extracted:
            extracted = self._extract_fallback(text, source_url)

        return self._to_raw_posting(extracted, text, source_url)

    def _extract_with_gemini(self, text: str, source_url: str) -> ExtractedPosting:
        """Perform layout-agnostic structured extraction using Gemini Flash."""
        prompt = f"""
You are an expert international executive contracting researcher and parsing engine.
Extract the job/contract posting information from the provided text into a strict JSON object.
Analyze whether this position is a B2B contract, freelance, interim, fractional, or permanent role in ANY language (English, German, French, Portuguese, Spanish, etc.).

Posting Content:
\"\"\"{text[:10000]}\"\"\"

Source URL: {source_url}

Output Instructions:
Respond ONLY with a valid JSON object matching this schema:
{{
  "title": "Exact professional role title",
  "company": "Hiring company name or agency (or 'Confidential Client')",
  "location": "Location / country / remote scope (e.g. 'London / Hybrid', 'São Paulo / Remote', 'Zurich / On-site')",
  "is_contract": <true if freelance, contract, B2B, PJ, outside IR35, interim, or advisory; false if pure permanent employee>,
  "contract_modality": "One of 'contract', 'freelance', 'b2b', 'outside_ir35', 'pj', 'interim', 'fractional', 'permanent'",
  "currency": "3-letter currency code (e.g. 'EUR', 'GBP', 'USD', 'CHF', 'BRL', 'TWD', 'AED')",
  "min_rate": <numeric lower rate value or null>,
  "max_rate": <numeric upper rate value or null>,
  "rate_period": "One of 'day', 'hour', 'month', 'year'",
  "required_skills": ["Skill1", "Skill2", "Skill3"],
  "clean_description": "Clean, dense 2-4 paragraph overview of core deliverables, mission scope, and requirements."
}}
"""
        response = self.client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        data = json.loads(response.text)
        return ExtractedPosting(**data)

    def _extract_fallback(self, text: str, source_url: str) -> ExtractedPosting:
        """Deterministic multi-lingual heuristic fallback when LLM is unavailable."""
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        first_lines = lines[:10]

        # 1. Title Heuristics
        title = "Executive Opportunity"
        for line in first_lines:
            if 5 < len(line) < 120 and any(w in line.lower() for w in [
                "lead", "architect", "director", "consultant", "engineer", "head of",
                "coach", "auditor", "manager", "ciso", "advisor", "developer", "expert",
                "specialist", "arquiteto", "engenheiro", "berater",
            ]):
                title = line
                break
        if title == "Executive Opportunity" and lines:
            title = lines[0][:100]

        # 2. Company Heuristics
        company = "Direct Enterprise Client"
        for line in first_lines:
            prefix_match = re.search(
                r"\b(?:organization|company|employer|client|empresa|unternehmen):\s*([A-Za-z0-9\s&.,\-]+)",
                line,
                re.IGNORECASE,
            )
            if prefix_match and len(prefix_match.group(1).strip()) > 2:
                candidate_company = prefix_match.group(1).strip()
                # Strip trailing location phrases like "at Dubai" or "in London"
                candidate_company = re.split(r"\s+(?:at|in|bei|chez)\s+", candidate_company, flags=re.IGNORECASE)[0]
                company = candidate_company.strip()
                break
            match = re.search(r"\b(?:at|bei|chez|na|no)\s+([A-Z][A-Za-z0-9\s&.,\-]+)", line)
            if match and len(match.group(1).strip()) > 2:
                company = match.group(1).strip()
                break
        if company == "Direct Enterprise Client" and source_url:
            parsed = urlparse(source_url)
            netloc = parsed.netloc.replace("www.", "").split(".")[0]
            if netloc and netloc not in ["jobs", "careers", "boards", "linkedin"]:
                company = netloc.capitalize()

        # 3. Contract Modality Detection
        t_lower = text.lower()
        is_contract = False
        modality = "permanent"

        if re.search(r"\b(outside\s*ir35|ir35\s*exempt)\b", t_lower):
            is_contract = True
            modality = "outside_ir35"
        elif re.search(r"\b(pj|pessoa\s*jur[íi]dica|prestador\s*de\s*servi[çc]os?)\b", t_lower):
            is_contract = True
            modality = "pj"
        elif re.search(r"\b(freelance|freelancer|freiberuflich|freiberufler|ind[ée]pendant)\b", t_lower):
            is_contract = True
            modality = "freelance"
        elif re.search(r"\b(b2b|contractor|contract\b|contracting|interim|fractional|tjm|tagessatz)\b", t_lower):
            is_contract = True
            modality = "contract"

        # 4. Currency and Compensation Detection
        currency = "EUR"
        min_rate = None
        max_rate = None
        period = "day"

        if "£" in text or "gbp" in t_lower:
            currency = "GBP"
        elif "chf" in t_lower:
            currency = "CHF"
        elif "aed" in t_lower:
            currency = "AED"
        elif "r$" in text or "brl" in t_lower or modality == "pj":
            currency = "BRL"
        elif "$" in text or "usd" in t_lower:
            currency = "USD"
        elif "€" in text or "eur" in t_lower or "tjm" in t_lower:
            currency = "EUR"

        # Rate search: range or single number
        num_pat = r"([0-9]{1,3}(?:[.,][0-9]{3})+|[0-9]{2,6})"
        curr_pat = r"(?:[£€$]|r\$|chf|aed)?"
        sep_pat = r"(?:\/|\bper\b|\bpro\b|\bpar\b|\bpor\b)"
        range_match = re.search(
            rf"{curr_pat}\s*{num_pat}\s*(?:-|to|\/)\s*{curr_pat}\s*{num_pat}\s*{curr_pat}\s*(?:{sep_pat}\s*)?(day|hour|tag|jour|hr|h|m[êe]s|month|ano|year)?",
            t_lower,
        )
        single_match = re.search(
            rf"{curr_pat}\s*{num_pat}\s*{curr_pat}\s*{sep_pat}\s*(day|hour|tag|jour|hr|h|m[êe]s|month|ano|year)",
            t_lower,
        )

        target_match = range_match or single_match
        if target_match:
            try:
                raw_min = target_match.group(1).replace(".", "").replace(",", "")
                min_rate = float(raw_min)
                if range_match and target_match.group(2):
                    raw_max = target_match.group(2).replace(".", "").replace(",", "")
                    max_rate = float(raw_max)
                    matched_period = target_match.group(3)
                else:
                    matched_period = target_match.group(2) if not range_match else target_match.group(3)

                if matched_period in ["hr", "hour", "h"]:
                    period = "hour"
                elif matched_period in ["mês", "mes", "month"]:
                    period = "month"
                else:
                    period = "day"
            except (ValueError, IndexError):
                pass

        # 5. Location Heuristics
        location = "Global / Remote"
        if re.search(r"\b(remote|100%\s*remote|home[\s\-]office|teletrabalho)\b", t_lower):
            location = "100% Remote"
        elif re.search(r"\b(hybrid|h[íi]brido)\b", t_lower):
            location = "Hybrid"

        return ExtractedPosting(
            title=title,
            company=company,
            location=location,
            is_contract=is_contract,
            contract_modality=modality,
            currency=currency,
            min_rate=min_rate,
            max_rate=max_rate,
            rate_period=period,
            clean_description=text[:4000],
        )

    def _to_raw_posting(self, ext: ExtractedPosting, full_raw_text: str, source_url: str) -> RawPosting:
        """Convert ExtractedPosting into a standard RawPosting for platform pipeline ingestion."""
        domain = urlparse(source_url).netloc if source_url else "universal_web"
        content_hash = hashlib.sha256(f"{ext.title}_{ext.company}_{source_url}".encode()).hexdigest()

        rate_banner = ""
        if ext.min_rate:
            rate_str = f"{ext.currency} {ext.min_rate:.0f}"
            if ext.max_rate:
                rate_str += f" - {ext.max_rate:.0f}"
            rate_banner = f"Rate: {rate_str} / {ext.rate_period}\n"

        enriched_text = (
            f"{ext.title} at {ext.company}\n"
            f"Location: {ext.location}\n"
            f"Contract Modality: {ext.contract_modality.upper()} (is_contract={ext.is_contract})\n"
            f"{rate_banner}\n"
            f"{ext.clean_description or full_raw_text[:3000]}"
        )

        return RawPosting(
            raw_id=f"raw_{content_hash[:16]}",
            source_platform=f"web_{domain.replace('.', '_')}",
            external_id=content_hash[:12],
            title=ext.title,
            company=ext.company,
            location_raw=ext.location,
            full_text=enriched_text,
            published_at=datetime.now(timezone.utc),
            raw_url=source_url,
            ingested_at=datetime.now(timezone.utc),
        )
