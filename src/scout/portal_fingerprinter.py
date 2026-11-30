"""Autonomous ATS Portal Fingerprinter and Domain Discovery Engine.

Inspects target URLs and webpage HTML to identify underlying Enterprise ATS backends
(Greenhouse, Lever, Ashby, Workable) hiding behind custom careers domains
(e.g., 'careers.company.com').
Automatically registers newly discovered boards into UniversalATSConnector,
closing the self-evolution loop from single-URL discovery to direct JSON feed ingestion.
"""

import json
import logging
import re
from pathlib import Path
from urllib.parse import urlparse

from src.config import settings
from src.connectors.universal_ats import UniversalATSConnector

logger = logging.getLogger(__name__)


class FingerprintResult:
    """Detection result for an inspected URL or HTML page."""

    def __init__(self, ats_type: str | None = None, board_token: str | None = None, confidence: float = 0.0):
        self.ats_type = ats_type  # greenhouse, lever, ashby, workable, or None
        self.board_token = board_token
        self.confidence = confidence

    @property
    def is_detected(self) -> bool:
        return bool(self.ats_type and self.board_token)

    def to_dict(self) -> dict[str, str | float | None]:
        return {
            "ats_type": self.ats_type,
            "board_token": self.board_token,
            "confidence": self.confidence,
        }


class PortalFingerprinter:
    """Identifies and registers underlying ATS endpoints from arbitrary career domains."""

    def __init__(
        self,
        registry_path: Path | None = None,
        ats_connector: UniversalATSConnector | None = None,
    ):
        self.registry_path = registry_path or (settings.data_dir / "fingerprinted_portals.json")
        self.ats_connector = ats_connector or UniversalATSConnector()
        self.registry: dict[str, dict[str, str]] = self._load_registry()

    def _load_registry(self) -> dict[str, dict[str, str]]:
        if not self.registry_path.exists():
            return {}
        try:
            return json.loads(self.registry_path.read_text(encoding="utf-8"))
        except Exception as e:
            logger.warning(f"PortalFingerprinter: Failed to load registry: {e}")
            return {}

    def save_registry(self) -> None:
        try:
            self.registry_path.parent.mkdir(parents=True, exist_ok=True)
            self.registry_path.write_text(json.dumps(self.registry, indent=2), encoding="utf-8")
        except Exception as e:
            logger.warning(f"PortalFingerprinter: Failed to save registry: {e}")

    def fingerprint_url(self, url: str, html_content: str = "") -> FingerprintResult:
        """Inspect URL and optional page content to detect ATS backend."""
        parsed = urlparse(url)
        netloc = parsed.netloc.lower()
        path = parsed.path.strip("/")

        # 1. Direct ATS URL Patterns
        # Greenhouse: boards.greenhouse.io/{board_token}/... or job-boards.greenhouse.io/{board_token}
        if "greenhouse.io" in netloc:
            parts = [p for p in path.split("/") if p and p != "embed"]
            token = parts[0] if parts else ""
            if token:
                return self._register_and_return(url, "greenhouse", token, 1.0)

        # Lever: jobs.lever.co/{company_slug}/...
        if "lever.co" in netloc:
            parts = [p for p in path.split("/") if p]
            token = parts[0] if parts else ""
            if token:
                return self._register_and_return(url, "lever", token, 1.0)

        # Ashby: jobs.ashbyhq.com/{board_name}/...
        if "ashbyhq.com" in netloc:
            parts = [p for p in path.split("/") if p]
            token = parts[0] if parts else ""
            if token:
                return self._register_and_return(url, "ashby", token, 1.0)

        # Workable: apply.workable.com/{company}/...
        if "workable.com" in netloc:
            parts = [p for p in path.split("/") if p]
            token = parts[0] if parts else ""
            if token:
                return self._register_and_return(url, "workable", token, 1.0)

        # 2. Inspect embedded HTML content for ATS scripts or iframes
        if html_content:
            # Greenhouse iframe or script: boards.greenhouse.io/embed/job_board.js?for={token}
            gh_match = re.search(r"greenhouse\.io/(?:embed/)?(?:job_board(?:\.js)?\?for=|v1/boards/)([a-zA-Z0-9_\-]+)", html_content)
            if gh_match:
                return self._register_and_return(url, "greenhouse", gh_match.group(1), 0.95)

            # Lever script: api.lever.co/v0/postings/([a-zA-Z0-9_\-]+)
            lever_match = re.search(r"lever\.co/(?:v0/)?postings/([a-zA-Z0-9_\-]+)", html_content)
            if lever_match:
                return self._register_and_return(url, "lever", lever_match.group(1), 0.95)

            # Ashby iframe or script: ashbyhq\.com/(?:posting-api/job-board/)?([a-zA-Z0-9_\-]+)
            ashby_match = re.search(r"ashbyhq\.com/(?:posting-api/job-board/)?([a-zA-Z0-9_\-]+)", html_content)
            if ashby_match and ashby_match.group(1) not in ["static", "api"]:
                return self._register_and_return(url, "ashby", ashby_match.group(1), 0.90)

        return FingerprintResult(None, None, 0.0)

    def _register_and_return(self, url: str, ats_type: str, board_token: str, confidence: float) -> FingerprintResult:
        domain = urlparse(url).netloc
        self.registry[domain] = {
            "ats_type": ats_type,
            "board_token": board_token,
            "detected_at": str(url),
        }
        self.save_registry()

        # Wire into ATS Connector to evolve future ingestion
        self.ats_connector.add_company_board(ats_type, board_token)
        logger.info(f"PortalFingerprinter: Fingerprinted {domain} as {ats_type} board '{board_token}'")

        return FingerprintResult(ats_type, board_token, confidence)
