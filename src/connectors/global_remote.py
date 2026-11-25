"""Global 100% Remote Tech Connector (Priority Rank 3).

Aggregates high-yield remote engineering, architecture, and agile leadership contracts
from RemoteOK, Jobicy Worldwide, Remotive, and We Work Remotely.
"""

import hashlib
import json
import logging
from datetime import datetime, timezone
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup

from src.connectors.base import BaseConnector
from src.models.lead import RawPosting

logger = logging.getLogger(__name__)


class GlobalRemoteConnector(BaseConnector):
    """Fetches high-quality 100% remote opportunities from global tech aggregators."""

    platform_name: str = "global"
    priority_rank: int = 3

    # Direct free JSON endpoints with native remote & contract filtering
    ENDPOINTS = [
        # RemoteOK: High-yield tech and contractor postings
        {
            "name": "remoteok_api",
            "url": "https://remoteok.com/api",
            "params": None,
        },
        # Jobicy: Native support for Worldwide remote contracts
        {
            "name": "jobicy_api",
            "url": "https://jobicy.com/api/v2/remote-jobs",
            "params": {"count": 50, "geo": "anywhere"},
        },
        # Remotive: Developer & AI focused remote jobs
        {
            "name": "remotive_api",
            "url": "https://remotive.com/api/remote-jobs",
            "params": {"category": "software-dev", "limit": 50},
        },
    ]

    FEEDS = [
        {
            "name": "wwr_programming",
            "url": "https://weworkremotely.com/categories/remote-full-stack-programming-jobs.rss",
            "type": "rss",
        }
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

    def _parse_remoteok(self, data: list) -> list[RawPosting]:
        postings = []
        if not isinstance(data, list):
            return postings

        for j in data:
            if not isinstance(j, dict):
                continue
            # RemoteOK items might include a legal notice object at index 0
            if not j.get("position") or not j.get("company"):
                continue

            title = j.get("position", "")
            company = j.get("company", "Global Tech Co")
            url = j.get("url") or j.get("apply_url", "")
            tags = ", ".join(j.get("tags") or [])
            salary_min = j.get("salary_min", 0)
            salary_max = j.get("salary_max", 0)
            location = j.get("location") or "Worldwide Remote"

            salary_str = ""
            if salary_min or salary_max:
                salary_str = f"Salary / Rate: ${salary_min} - ${salary_max} / year"

            desc_raw = j.get("description", "")
            clean_desc = self._clean_html(desc_raw)
            ext_id = str(j.get("id") or url)

            raw_id = f"remoteok_{hashlib.sha256(ext_id.encode('utf-8')).hexdigest()[:16]}"
            postings.append(
                RawPosting(
                    raw_id=raw_id,
                    source_platform="remoteok",
                    external_id=ext_id,
                    title=title.strip(),
                    company=company.strip(),
                    location_raw=f"{location} (100% Remote)",
                    full_text=f"{title}\nCompany: {company}\n{salary_str}\nTags: {tags}\n\n{clean_desc}",
                    published_at=datetime.now(timezone.utc),
                    raw_url=url.strip(),
                )
            )
        return postings

    def _parse_rss(self, xml_content: str, source_tag: str) -> list[RawPosting]:
        postings: list[RawPosting] = []
        if not xml_content or ("<rss" not in xml_content.lower() and "<feed" not in xml_content.lower()):
            return postings

        try:
            root = ET.fromstring(xml_content)
            items = root.findall(".//item")
            for item in items:
                title_elem = item.find("title")
                title = title_elem.text if title_elem is not None and title_elem.text else ""

                link_elem = item.find("link")
                link = link_elem.text if link_elem is not None and link_elem.text else ""

                desc_elem = item.find("description")
                desc_raw = desc_elem.text if desc_elem is not None and desc_elem.text else ""
                clean_desc = self._clean_html(desc_raw)

                creator_elem = item.find("{http://purl.org/dc/elements/1.1/}creator") or item.find("author")
                company = "Global Tech Co"
                if creator_elem is not None and creator_elem.text:
                    company = creator_elem.text.strip()

                guid_elem = item.find("guid")
                ext_id = guid_elem.text if guid_elem is not None and guid_elem.text else link
                if not ext_id:
                    ext_id = hashlib.sha256(f"{title}_{link}".encode("utf-8")).hexdigest()

                raw_id = f"{source_tag}_{hashlib.sha256(ext_id.encode('utf-8')).hexdigest()[:16]}"
                postings.append(
                    RawPosting(
                        raw_id=raw_id,
                        source_platform=source_tag,
                        external_id=ext_id,
                        title=title.strip(),
                        company=company,
                        location_raw="Global Remote",
                        full_text=f"{title}\n\n{clean_desc}",
                        published_at=datetime.now(timezone.utc),
                        raw_url=link.strip(),
                    )
                )
        except Exception as e:
            logger.warning(f"Error parsing Global RSS from {source_tag}: {e}")

        return postings

    def fetch_postings(self) -> list[RawPosting]:
        all_postings: list[RawPosting] = []

        # 1. JSON Endpoints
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
                elif ep["name"] == "remoteok_api":
                    parsed = self._parse_remoteok(data)
                else:
                    parsed = []

                all_postings.extend(parsed)
                logger.info(f"Global remote connector fetched {len(parsed)} postings from {ep['name']}")
            except Exception as e:
                logger.warning(f"Failed to fetch {ep['name']}: {e}")

        # 2. RSS Feeds
        for feed in self.FEEDS:
            try:
                xml_data = self.fetch_url(feed["url"])
                parsed = self._parse_rss(xml_data, feed["name"])
                all_postings.extend(parsed)
                logger.info(f"Global remote connector fetched {len(parsed)} postings from {feed['name']}")
            except Exception as e:
                logger.warning(f"Failed to fetch {feed['name']}: {e}")

        return all_postings
