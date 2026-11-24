"""Europe & UK Contract Connector (Priority Rank 1)."""

import hashlib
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
            "url": "https://www.free-work.com/fr/tech-it/jobs/feed/rss",
            "type": "rss",
        },
        # We Work Remotely - Management & Tech Delivery
        {
            "name": "wwr_management_remote",
            "url": "https://weworkremotely.com/categories/remote-management-and-finance-jobs.rss",
            "type": "rss",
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
            # Standard RSS channel/item
            items = root.findall(".//item")
            if not items:
                # Atom feed fallback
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
                company = "Enterprise Client"
                if creator_elem is not None and creator_elem.text:
                    company = creator_elem.text

                pub_date = datetime.now(timezone.utc)
                guid_elem = self._find_elem(item, "guid", "{http://www.w3.org/2005/Atom}id")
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
                        company=company.strip(),
                        location_raw="Europe / Remote",
                        full_text=f"{title}\n\n{clean_desc}",
                        published_at=pub_date,
                        raw_url=link.strip(),
                    )
                )
        except Exception as e:
            logger.warning(f"Error parsing RSS from {source_tag}: {e}")

        return postings

    def fetch_postings(self) -> list[RawPosting]:
        all_postings: list[RawPosting] = []

        for feed in self.FEEDS:
            try:
                xml_data = self.fetch_url(feed["url"])
                parsed = self._parse_rss(xml_data, feed["name"])
                all_postings.extend(parsed)
                logger.info(f"Europe/UK connector fetched {len(parsed)} postings from {feed['name']}")
            except Exception as e:
                logger.warning(f"Failed to fetch {feed['name']}: {e}")

        return all_postings
