"""Abstract base connector with caching, retries, and rate limiting."""

import hashlib
import json
import logging
import time
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import httpx

from src.config import settings
from src.models.lead import RawPosting

logger = logging.getLogger(__name__)


class BaseConnector(ABC):
    """Base class for all job board and feed connectors."""

    platform_name: str = "base"
    priority_rank: int = 1  # 1 = Europe/UK, 2 = GCC/MENA, 3 = Global Remote

    def __init__(self, cache_ttl_hours: int = 12):
        self.cache_ttl_seconds = cache_ttl_hours * 3600
        self.cache_dir = settings.cache_dir / self.platform_name
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.headers = {
            "User-Agent": settings.user_agent,
            "Accept": "application/json, application/xml, text/xml, */*",
        }

    def _cache_path(self, key: str) -> Path:
        hashed = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return self.cache_dir / f"{hashed}.json"

    def _read_cache(self, key: str) -> Any | None:
        path = self._cache_path(key)
        if not path.exists():
            return None
        try:
            mtime = path.stat().st_mtime
            if time.time() - mtime > self.cache_ttl_seconds:
                return None
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception as e:
            logger.debug(f"Cache read error for {key}: {e}")
            return None

    def _write_cache(self, key: str, data: Any) -> None:
        path = self._cache_path(key)
        try:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            logger.debug(f"Cache write error for {key}: {e}")

    def _clean_html(self, raw_html: str) -> str:
        """Strip HTML tags and normalize whitespace."""
        if not raw_html:
            return ""
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(raw_html, "html.parser")
        return soup.get_text(separator=" ", strip=True)

    def _find_elem(self, item: Any, *tags: str) -> Any | None:
        """Find the first matching child element among specified tag candidates."""
        for t in tags:
            el = item.find(t)
            if el is not None:
                return el
        return None

    def fetch_url(self, url: str, params: dict[str, Any] | None = None, use_cache: bool = True) -> str:
        """Fetch URL with retries, exponential backoff, and local caching."""
        cache_key = f"{url}_{json.dumps(params or {}, sort_keys=True)}"
        if use_cache:
            cached = self._read_cache(cache_key)
            if cached is not None:
                return cached.get("content", "")

        last_error = None
        for attempt in range(1, settings.max_retries + 1):
            try:
                with httpx.Client(timeout=settings.http_timeout_seconds, headers=self.headers, follow_redirects=True) as client:
                    response = client.get(url, params=params)
                    if response.status_code == 429:
                        last_error = f"HTTP 429 Too Many Requests on {url}"
                        wait = min(30, 2 ** attempt)
                        logger.warning(f"Rate limited (429) on {url}. Sleeping {wait}s...")
                        time.sleep(wait)
                        continue
                    response.raise_for_status()
                    content = response.text
                    if use_cache:
                        self._write_cache(cache_key, {"content": content, "timestamp": time.time()})
                    return content
            except Exception as e:
                last_error = e
                wait = min(15, 2 ** (attempt - 1))
                logger.warning(f"Fetch failed for {url} (attempt {attempt}/{settings.max_retries}): {e}. Retrying in {wait}s...")
                time.sleep(wait)

        logger.error(f"Failed to fetch {url} after {settings.max_retries} attempts: {last_error}")
        return ""

    @abstractmethod
    def fetch_postings(self) -> list[RawPosting]:
        """Fetch and return standardized raw postings."""
        pass
