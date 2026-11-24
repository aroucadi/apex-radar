"""Global 100% Remote Tech Connector (Priority Rank 3)."""

import hashlib
import json
import logging
from datetime import datetime, timezone
from bs4 import BeautifulSoup

from src.connectors.base import BaseConnector
from src.models.lead import RawPosting

logger = logging.getLogger(__name__)


class GlobalRemoteConnector(BaseConnector):
    """Fetches high-quality 100% remote opportunities from global tech aggregators."""

    platform_name: str = "global_remote"
    priority_rank: int = 3

    # Direct free JSON endpoints with native remote & contract filtering
    ENDPOINTS = [
        # Jobicy: Native support for EMEA / Worldwide remote contracts
        {
            "name": "jobicy_api",
            "url": "https://jobicy.com/api/v2/remote-jobs",
            "params": {"count": 50, "geo": "emea", "industry": "engineering"},
        },
        # Remotive: Developer & AI focused remote jobs
        {
            "name": "remotive_api",
            "url": "https://remotive.com/api/remote-jobs",
            "params": {"category": "software-dev", "limit": 50},
        },
    ]

    def _clean_html(self, raw_html: str) -> str:
        if not raw_html:
            return ""
        soup = BeautifulSoup(raw_html, "html.parser")
        return soup.get_text(separator=" ", strip=True)

    def _parse_jobicy(self, data: dict) -> list[RawPosting]:
        postings = []
        jobs = data.get("jobs", [])
        for j in jobs:
            title = j.get("jobTitle", "")
            company = j.get("companyName", "Tech Scaleup")
            url = j.get("url", "")
            desc_raw = j.get("jobDescription", "")
            clean_desc = self._clean_html(desc_raw)
            ext_id = str(j.get("id") or url)

            raw_id = f"jobicy_{hashlib.sha256(ext_id.encode('utf-8')).hexdigest()[:16]}"
            postings.append(
                RawPosting(
                    raw_id=raw_id,
                    source_platform="jobicy",
                    external_id=ext_id,
                    title=title.strip(),
                    company=company.strip(),
                    location_raw=j.get("jobGeo", "Global Remote"),
                    full_text=f"{title}\nJob Type: {j.get('jobType', '')}\n\n{clean_desc}",
                    published_at=datetime.now(timezone.utc),
                    raw_url=url.strip(),
                )
            )
        return postings

    def _parse_remotive(self, data: dict) -> list[RawPosting]:
        postings = []
        jobs = data.get("jobs", [])
        for j in jobs:
            title = j.get("title", "")
            company = j.get("company_name", "Global Remote Co")
            url = j.get("url", "")
            desc_raw = j.get("description", "")
            clean_desc = self._clean_html(desc_raw)
            ext_id = str(j.get("id") or url)

            raw_id = f"remotive_{hashlib.sha256(ext_id.encode('utf-8')).hexdigest()[:16]}"
            postings.append(
                RawPosting(
                    raw_id=raw_id,
                    source_platform="remotive",
                    external_id=ext_id,
                    title=title.strip(),
                    company=company.strip(),
                    location_raw=j.get("candidate_required_location", "Worldwide Remote"),
                    full_text=f"{title}\nJob Type: {j.get('job_type', '')}\nSalary: {j.get('salary', '')}\n\n{clean_desc}",
                    published_at=datetime.now(timezone.utc),
                    raw_url=url.strip(),
                )
            )
        return postings

    def fetch_postings(self) -> list[RawPosting]:
        all_postings: list[RawPosting] = []

        for ep in self.ENDPOINTS:
            try:
                resp_text = self.fetch_url(ep["url"], params=ep.get("params"))
                if not resp_text:
                    continue
                data = json.loads(resp_text)
                if ep["name"] == "jobicy_api":
                    parsed = self._parse_jobicy(data)
                elif ep["name"] == "remotive_api":
                    parsed = self._parse_remotive(data)
                else:
                    parsed = []

                all_postings.extend(parsed)
                logger.info(f"Global remote connector fetched {len(parsed)} postings from {ep['name']}")
            except Exception as e:
                logger.warning(f"Failed to fetch {ep['name']}: {e}")

        return all_postings
