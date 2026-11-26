"""Switzerland & DACH High-Yield Contract Connector (Priority Rank 1 / P0).

Focuses on the premier Swiss contractor market (CHF 1,000 - 1,800/day)
covering Zurich, Geneva, Lausanne, Basel, Bern, Zug, Nyon, and Swiss 100% remote mandates.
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


class SwitzerlandDACHConnector(BaseConnector):
    """Fetches high-yield Swiss and DACH contracts and remote opportunities."""

    platform_name: str = "switzerland"
    priority_rank: int = 1

    # Endpoints and Feeds for Swiss tech market
    SWISSDEVJOBS_API = "https://swissdevjobs.ch/api/jobsLight"
    JOBICY_CH_URL = "https://jobicy.com/api/v2/remote-jobs"
    FREEWORK_CH_FEED = "https://www.free-work.com/fr/tech-it/jobs/feed/rss?query=suisse"

    def _clean_html(self, raw_html: str) -> str:
        if not raw_html:
            return ""
        soup = BeautifulSoup(raw_html, "html.parser")
        return soup.get_text(separator=" ", strip=True)

    def _format_chf(self, val: int | float | None) -> str:
        if not val:
            return ""
        val_int = int(val)
        if val_int < 1000:
            val_int *= 1000
        return f"{val_int:,}".replace(",", "'")

    def _parse_swissdevjobs(self, data: list[dict]) -> list[RawPosting]:
        postings: list[RawPosting] = []
        for j in data:
            title = j.get("name", "")
            company = j.get("company", "Swiss Enterprise")
            city = j.get("actualCity") or j.get("cityCategory") or "Zurich"
            workplace = j.get("workplace", "remote")
            salary_from = j.get("annualSalaryFrom")
            salary_to = j.get("annualSalaryTo")
            technologies = j.get("technologies") or []
            job_url_slug = j.get("jobUrl", "")
            full_url = f"https://swissdevjobs.ch/jobs/{job_url_slug}" if job_url_slug else ""
            ext_id = str(j.get("_id") or job_url_slug)

            # Build rich Swiss context text
            salary_str = ""
            if salary_from and salary_to:
                salary_str = f"CHF {self._format_chf(salary_from)} - CHF {self._format_chf(salary_to)} / year (Swiss Francs)"
            elif salary_from:
                salary_str = f"CHF {self._format_chf(salary_from)} / year (Swiss Francs)"

            tech_str = ", ".join(technologies) if isinstance(technologies, list) else str(technologies)
            full_text = (
                f"{title}\n"
                f"Company: {company}\n"
                f"Location: {city}, Switzerland ({workplace})\n"
                f"Contract / Rate: {salary_str or 'High-Yield Swiss Mandate'}\n"
                f"Technologies: {tech_str}\n\n"
                f"High-impact mandate in {city}, Switzerland ({workplace}). "
                f"Targeting senior delivery, architecture, and agile coaching leadership."
            )

            raw_id = f"swissdev_{hashlib.sha256(ext_id.encode('utf-8')).hexdigest()[:16]}"
            postings.append(
                RawPosting(
                    raw_id=raw_id,
                    source_platform="swissdevjobs",
                    external_id=ext_id,
                    title=title.strip(),
                    company=company.strip(),
                    location_raw=f"Switzerland - {city} ({workplace})",
                    full_text=full_text,
                    published_at=datetime.now(timezone.utc),
                    raw_url=full_url,
                )
            )
        return postings

    def _parse_jobicy(self, data: dict) -> list[RawPosting]:
        postings: list[RawPosting] = []
        jobs = data.get("jobs", [])
        for j in jobs:
            title = j.get("jobTitle", "")
            company = j.get("companyName", "Swiss / EMEA Scaleup")
            url = j.get("url", "")
            desc_raw = j.get("jobDescription", "")
            clean_desc = self._clean_html(desc_raw)
            ext_id = str(j.get("id") or url)

            raw_id = f"jobicy_ch_{hashlib.sha256(ext_id.encode('utf-8')).hexdigest()[:16]}"
            postings.append(
                RawPosting(
                    raw_id=raw_id,
                    source_platform="jobicy_switzerland",
                    external_id=ext_id,
                    title=title.strip(),
                    company=company.strip(),
                    location_raw="Switzerland / Remote",
                    full_text=f"{title}\nJob Type: {j.get('jobType', '')}\nRegion: Switzerland / DACH\n\n{clean_desc}",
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
                company = creator_elem.text.strip() if creator_elem is not None and creator_elem.text else "Swiss Enterprise Client"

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
                        location_raw="Switzerland / Swiss Remote",
                        full_text=f"{title}\nLocation: Switzerland\n\n{clean_desc}",
                        published_at=datetime.now(timezone.utc),
                        raw_url=link.strip(),
                    )
                )
        except Exception as e:
            logger.warning(f"Error parsing Swiss RSS from {source_tag}: {e}")

        return postings

    def fetch_postings(self) -> list[RawPosting]:
        all_postings: list[RawPosting] = []

        # 1. SwissDevJobs API
        try:
            resp = self.fetch_url(self.SWISSDEVJOBS_API)
            if resp:
                data = json.loads(resp)
                if isinstance(data, list):
                    parsed = self._parse_swissdevjobs(data)
                    all_postings.extend(parsed)
                    logger.info(f"SwissDevJobs fetched {len(parsed)} postings")
        except Exception as e:
            logger.warning(f"Failed to fetch SwissDevJobs: {e}")

        # 2. Jobicy Switzerland Remote API
        try:
            resp = self.fetch_url(self.JOBICY_CH_URL, params={"geo": "switzerland", "count": 50})
            if resp:
                data = json.loads(resp)
                parsed = self._parse_jobicy(data)
                all_postings.extend(parsed)
                logger.info(f"Jobicy Switzerland fetched {len(parsed)} postings")
        except Exception as e:
            logger.warning(f"Failed to fetch Jobicy Switzerland: {e}")

        # 3. Free-Work Switzerland RSS
        try:
            xml_data = self.fetch_url(self.FREEWORK_CH_FEED)
            if xml_data:
                parsed = self._parse_rss(xml_data, "free_work_switzerland")
                all_postings.extend(parsed)
                logger.info(f"Free-Work Switzerland fetched {len(parsed)} postings")
        except Exception as e:
            logger.warning(f"Failed to fetch Free-Work Switzerland: {e}")

        return all_postings
