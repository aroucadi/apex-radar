"""GCC & MENA Regional Connector (Priority Rank 2)."""

import hashlib
import logging
from datetime import datetime, timezone
from xml.etree import ElementTree as ET
from bs4 import BeautifulSoup

from src.connectors.base import BaseConnector
from src.models.lead import RawPosting

logger = logging.getLogger(__name__)


class GCCMenaConnector(BaseConnector):
    """Fetches high-yield GCC / MENA regional remote contracts and advisory roles."""

    platform_name: str = "gcc_mena"
    priority_rank: int = 2

    # Regional feeds covering UAE, Saudi Arabia, and MENA / EMEA tech hubs
    FEEDS = [
        {
            "name": "wwr_product_emea",
            "url": "https://weworkremotely.com/categories/remote-product-jobs.rss",
            "type": "rss",
        },
        {
            "name": "wwr_devops_emea",
            "url": "https://weworkremotely.com/categories/remote-devops-sysadmin-jobs.rss",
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
            items = root.findall(".//item")
            for item in items:
                title_elem = self._find_elem(item, "title")
                title = title_elem.text if title_elem is not None and title_elem.text else ""

                link_elem = self._find_elem(item, "link")
                link = link_elem.text if link_elem is not None and link_elem.text else ""

                desc_elem = self._find_elem(item, "description")
                desc_raw = desc_elem.text if desc_elem is not None and desc_elem.text else ""
                clean_desc = self._clean_html(desc_raw)

                creator_elem = self._find_elem(item, "{http://purl.org/dc/elements/1.1/}creator", "author")
                company = "MENA Tech / Advisory Client"
                if creator_elem is not None and creator_elem.text:
                    company = creator_elem.text

                guid_elem = self._find_elem(item, "guid")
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
                        location_raw="GCC / MENA Remote",
                        full_text=f"{title}\n\n{clean_desc}",
                        published_at=datetime.now(timezone.utc),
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
                logger.info(f"GCC/MENA connector fetched {len(parsed)} postings from {feed['name']}")
            except Exception as e:
                logger.warning(f"Failed to fetch {feed['name']}: {e}")

        return all_postings
