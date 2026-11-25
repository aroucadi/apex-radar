"""Europe & UK Contract Connector (Priority Rank 1).

Focuses on high-yield UK Remote (Outside IR35, £600 - £1,000+/day)
and European Pan-Continental IT contracts (TJM €700 - €1,200/day).
"""

import hashlib
import json
import logging
import re
from datetime import datetime, timezone
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup

from src.connectors.base import BaseConnector
from src.models.lead import RawPosting

logger = logging.getLogger(__name__)


class EuropeUKConnector(BaseConnector):
    """Fetches high-yield European & UK IT freelance/contract opportunities."""

    platform_name: str = "europe_uk"
    priority_rank: int = 1

    # High-yield feeds and query targets across Europe and the UK
    FEEDS = [
        # Free-Work (France & Europe IT Freelance) - Tech & Delivery Feeds
        {
            "name": "free_work_freelance",
            "url": "https://www.free-work.com/fr/tech-it/jobs/feed/rss?contracts=freelance",
            "type": "rss",
        },
        # We Work Remotely - Management & Tech Delivery
        {
            "name": "wwr_management_remote",
            "url": "https://weworkremotely.com/categories/remote-management-and-finance-jobs.rss",
            "type": "rss",
        },
        # We Work Remotely - DevOps & Cloud Infrastructure
        {
            "name": "wwr_devops_emea",
            "url": "https://weworkremotely.com/categories/remote-devops-sysadmin-jobs.rss",
            "type": "rss",
        },
    ]

    ENDPOINTS = [
        # Jobicy: Native UK remote roles (£ GBP, Outside IR35)
        {
            "name": "jobicy_uk",
            "url": "https://jobicy.com/api/v2/remote-jobs",
            "params": {"geo": "uk", "count": 50},
        },
        # Jobicy: Pan-European remote contracts
        {
            "name": "jobicy_europe",
            "url": "https://jobicy.com/api/v2/remote-jobs",
            "params": {"geo": "europe", "count": 50},
        },
    ]

    def _clean_html(self, raw_html: str) -> str:
        if not raw_html:
            return ""
        soup = BeautifulSoup(raw_html, "html.parser")
        return soup.get_text(separator=" ", strip=True)

    def _find_elem(self, item, *tags):
        for t in tags:
            el = item.find(t)
            if el is not None:
                return el
        return None

    def _parse_rss(self, xml_content: str, source_tag: str) -> list[RawPosting]:
        postings: list[RawPosting] = []
        if not xml_content or ("<rss" not in xml_content.lower() and "<feed" not in xml_content.lower()):
            return postings

        try:
            root = ET.fromstring(xml_content)
            items = root.findall(".//item")
            if not items:
                items = root.findall(".//{http://www.w3.org/2005/Atom}entry")

            for item in items:
                title_elem = self._find_elem(item, "title", "{http://www.w3.org/2005/Atom}title")
                title = title_elem.text if title_elem is not None and title_elem.text else ""

                link_elem = self._find_elem(item, "link", "{http://www.w3.org/2005/Atom}link")
                link = ""
                if link_elem is not None:
                    link = link_elem.text or link_elem.attrib.get("href", "")

                desc_elem = self._find_elem(
                    item,
                    "description",
                    "content",
                    "{http://www.w3.org/2005/Atom}content",
                    "{http://www.w3.org/2005/Atom}summary",
                )
                desc_raw = desc_elem.text if desc_elem is not None and desc_elem.text else ""
                clean_desc = self._clean_html(desc_raw)

                creator_elem = self._find_elem(
                    item,
                    "{http://purl.org/dc/elements/1.1/}creator",
                    "author",
                    "{http://www.w3.org/2005/Atom}author",
                )
                company = "European Client"
                if creator_elem is not None and creator_elem.text:
                    company = creator_elem.text.strip()

                pub_date = datetime.now(timezone.utc)
                guid_elem = self._find_elem(item, "guid", "{http://www.w3.org/2005/Atom}id")
                ext_id = guid_elem.text if guid_elem is not None and guid_elem.text else link
                if not ext_id:
                    ext_id = hashlib.sha256(f"{title}_{link}".encode("utf-8")).hexdigest()

                raw_id = f"{source_tag}_{hashlib.sha256(ext_id.encode('utf-8')).hexdigest()[:16]}"

                loc_raw = "Europe / Remote"
                if "uk" in source_tag or any(k in f"{title} {clean_desc}".lower() for k in ["outside ir35", "london", "united kingdom", "gbp"]):
                    loc_raw = "UK / Remote"

                postings.append(
                    RawPosting(
                        raw_id=raw_id,
                        source_platform=source_tag,
                        external_id=ext_id,
                        title=title.strip(),
                        company=company,
                        location_raw=loc_raw,
                        full_text=f"{title}\n\n{clean_desc}",
                        published_at=pub_date,
                        raw_url=link.strip(),
                    )
                )
        except Exception as e:
            logger.warning(f"Error parsing RSS from {source_tag}: {e}")

        return postings

    def _parse_jobicy(self, data: dict, source_tag: str) -> list[RawPosting]:
        postings: list[RawPosting] = []
        jobs = data.get("jobs", [])
        is_uk = "uk" in source_tag
        default_loc = "UK / Remote" if is_uk else "Europe / Remote"

        for j in jobs:
            title = j.get("jobTitle", "")
            company = j.get("companyName", "Tech Scaleup")
            url = j.get("url", "")
            desc_raw = j.get("jobDescription", "")
            clean_desc = self._clean_html(desc_raw)
            ext_id = str(j.get("id") or url)

            raw_id = f"{source_tag}_{hashlib.sha256(ext_id.encode('utf-8')).hexdigest()[:16]}"
            postings.append(
                RawPosting(
                    raw_id=raw_id,
                    source_platform=source_tag,
                    external_id=ext_id,
                    title=title.strip(),
                    company=company.strip(),
                    location_raw=j.get("jobGeo", default_loc),
                    full_text=f"{title}\nJob Type: {j.get('jobType', '')}\nRegion: {default_loc}\n\n{clean_desc}",
                    published_at=datetime.now(timezone.utc),
                    raw_url=url.strip(),
                )
            )
        return postings

    def fetch_postings(self) -> list[RawPosting]:
        all_postings: list[RawPosting] = []

        # 1. RSS Feeds
        for feed in self.FEEDS:
            try:
                xml_data = self.fetch_url(feed["url"])
                parsed = self._parse_rss(xml_data, feed["name"])
                all_postings.extend(parsed)
                logger.info(f"Europe/UK connector fetched {len(parsed)} postings from {feed['name']}")
            except Exception as e:
                logger.warning(f"Failed to fetch {feed['name']}: {e}")

        # 2. JSON Endpoints (UK & Europe)
        for ep in self.ENDPOINTS:
            try:
                resp = self.fetch_url(ep["url"], params=ep.get("params"))
                if resp:
                    data = json.loads(resp)
                    parsed = self._parse_jobicy(data, ep["name"])
                    all_postings.extend(parsed)
                    logger.info(f"Europe/UK connector fetched {len(parsed)} postings from {ep['name']}")
            except Exception as e:
                logger.warning(f"Failed to fetch {ep['name']}: {e}")

        return all_postings
