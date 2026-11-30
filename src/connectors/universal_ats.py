"""Universal Public ATS Connector (Greenhouse, Lever, Ashby).

Directly accesses unblocked, structured JSON job feeds from modern global tech
and enterprise employers without web scraping or DOM fragility.
Supports Lever, Greenhouse, and Ashby public board APIs with dynamic company registration.
"""

import json
import logging
from datetime import datetime, timezone
from typing import ClassVar

from src.connectors.base import BaseConnector
from src.models.lead import RawPosting

logger = logging.getLogger(__name__)


class UniversalATSConnector(BaseConnector):
    """Direct JSON feed connector for public Enterprise ATS endpoints."""

    platform_name: str = "universal_ats"
    priority_rank: int = 2

    # High-yield enterprise & tech companies known for remote/contract mandates
    DEFAULT_BOARDS: ClassVar[dict[str, list[str]]] = {
        "greenhouse": [
            "gitlab",
            "automattic",
            "canonical",
            "cloudflare",
            "elastic",
            "hashicorp",
        ],
        "lever": [
            "kinsta",
            "auth0",
            "buffer",
            "hotjar",
        ],
        "ashby": [
            "retool",
            "linear",
            "posthog",
            "modal",
        ],
    }

    def __init__(self, cache_ttl_hours: int = 12):
        super().__init__(cache_ttl_hours=cache_ttl_hours)
        self.boards = {k: list(v) for k, v in self.DEFAULT_BOARDS.items()}

    def add_company_board(self, ats_type: str, board_token: str) -> None:
        """Register a new enterprise company ATS board at runtime."""
        ats_type = ats_type.lower()
        if ats_type not in self.boards:
            self.boards[ats_type] = []
        if board_token not in self.boards[ats_type]:
            self.boards[ats_type].append(board_token)
            logger.info(f"UniversalATSConnector: Registered {ats_type} board for '{board_token}'")

    def fetch_postings(self) -> list[RawPosting]:
        """Fetch all postings across registered ATS boards."""
        postings: list[RawPosting] = []

        # 1. Fetch Greenhouse boards
        for token in self.boards.get("greenhouse", []):
            try:
                postings.extend(self._fetch_greenhouse(token))
            except Exception as e:
                logger.warning(f"UniversalATSConnector: Error fetching Greenhouse board '{token}': {e}")

        # 2. Fetch Lever boards
        for token in self.boards.get("lever", []):
            try:
                postings.extend(self._fetch_lever(token))
            except Exception as e:
                logger.warning(f"UniversalATSConnector: Error fetching Lever board '{token}': {e}")

        # 3. Fetch Ashby boards
        for token in self.boards.get("ashby", []):
            try:
                postings.extend(self._fetch_ashby(token))
            except Exception as e:
                logger.warning(f"UniversalATSConnector: Error fetching Ashby board '{token}': {e}")

        logger.info(f"UniversalATSConnector: Ingested {len(postings)} structured postings across ATS endpoints.")
        return postings

    def _fetch_greenhouse(self, board_token: str) -> list[RawPosting]:
        """Fetch jobs from Greenhouse public API."""
        url = f"https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs?content=true"
        raw_json = self.fetch_url(url)
        if not raw_json:
            return []

        try:
            data = json.loads(raw_json)
        except Exception:
            return []

        jobs = data.get("jobs", [])
        postings: list[RawPosting] = []

        for job in jobs:
            title = str(job.get("title", "")).strip()
            job_id = str(job.get("id", ""))
            location = str(job.get("location", {}).get("name", "Remote"))
            content = job.get("content", "")
            clean_desc = self._clean_html(content)
            raw_url = str(job.get("absolute_url", ""))

            raw_id = f"gh_{board_token}_{job_id}"
            full_text = (
                f"{title} at {board_token.capitalize()}\n"
                f"Location: {location}\n"
                f"Source: Greenhouse Direct API\n\n"
                f"{clean_desc}"
            )

            postings.append(
                RawPosting(
                    raw_id=raw_id,
                    source_platform=f"ats_greenhouse_{board_token}",
                    external_id=job_id,
                    title=title,
                    company=board_token.capitalize(),
                    location_raw=location,
                    full_text=full_text,
                    published_at=datetime.now(timezone.utc),
                    raw_url=raw_url,
                    ingested_at=datetime.now(timezone.utc),
                )
            )

        return postings

    def _fetch_lever(self, company_slug: str) -> list[RawPosting]:
        """Fetch jobs from Lever public API."""
        url = f"https://api.lever.co/v0/postings/{company_slug}?mode=json"
        raw_json = self.fetch_url(url)
        if not raw_json:
            return []

        try:
            jobs = json.loads(raw_json)
        except Exception:
            return []

        if not isinstance(jobs, list):
            return []

        postings: list[RawPosting] = []
        for job in jobs:
            title = str(job.get("text", "")).strip()
            job_id = str(job.get("id", ""))
            categories = job.get("categories", {})
            location = str(categories.get("location", "Remote"))
            workplace = str(job.get("workplaceType", "remote"))
            desc = job.get("descriptionPlain", "") or self._clean_html(job.get("description", ""))
            raw_url = str(job.get("hostedUrl", ""))

            raw_id = f"lev_{company_slug}_{job_id}"
            full_text = (
                f"{title} at {company_slug.capitalize()}\n"
                f"Location: {location} ({workplace})\n"
                f"Source: Lever Direct API\n\n"
                f"{desc}"
            )

            postings.append(
                RawPosting(
                    raw_id=raw_id,
                    source_platform=f"ats_lever_{company_slug}",
                    external_id=job_id,
                    title=title,
                    company=company_slug.capitalize(),
                    location_raw=location,
                    full_text=full_text,
                    published_at=datetime.now(timezone.utc),
                    raw_url=raw_url,
                    ingested_at=datetime.now(timezone.utc),
                )
            )

        return postings

    def _fetch_ashby(self, board_name: str) -> list[RawPosting]:
        """Fetch jobs from Ashby public API."""
        url = f"https://api.ashbyhq.com/posting-api/job-board/{board_name}"
        raw_json = self.fetch_url(url)
        if not raw_json:
            return []

        try:
            data = json.loads(raw_json)
        except Exception:
            return []

        jobs = data.get("jobs", [])
        postings: list[RawPosting] = []

        for job in jobs:
            title = str(job.get("title", "")).strip()
            job_id = str(job.get("id", ""))
            location = str(job.get("location", "Remote"))
            comp_tier = job.get("compensation", {})
            comp_str = ""
            if comp_tier:
                comp_str = f"Compensation: {comp_tier.get('compensationSummary', '')}\n"

            desc = self._clean_html(job.get("descriptionHtml", ""))
            raw_url = str(job.get("jobUrl", ""))

            raw_id = f"ash_{board_name}_{job_id}"
            full_text = (
                f"{title} at {board_name.capitalize()}\n"
                f"Location: {location}\n"
                f"{comp_str}"
                f"Source: Ashby Direct API\n\n"
                f"{desc}"
            )

            postings.append(
                RawPosting(
                    raw_id=raw_id,
                    source_platform=f"ats_ashby_{board_name}",
                    external_id=job_id,
                    title=title,
                    company=board_name.capitalize(),
                    location_raw=location,
                    full_text=full_text,
                    published_at=datetime.now(timezone.utc),
                    raw_url=raw_url,
                    ingested_at=datetime.now(timezone.utc),
                )
            )

        return postings
