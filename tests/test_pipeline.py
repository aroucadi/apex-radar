"""Integration tests for the complete Radar pipeline."""

import tempfile
from datetime import datetime, timezone
from pathlib import Path

from src.connectors.base import BaseConnector
from src.models.lead import RawPosting
from src.pipeline.orchestrator import RadarOrchestrator
from src.storage.database import Database


class MockConnector(BaseConnector):
    platform_name: str = "mock_source"

    def __init__(self, raw_postings: list[RawPosting]):
        super().__init__()
        self._postings = raw_postings

    def fetch_postings(self) -> list[RawPosting]:
        return self._postings


def test_full_pipeline_run():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = Path(f.name)
    db = Database(db_path=db_path)

    raw_items = [
        # Item 1: High-match Tier-A remote contract (Should pass & trigger alert)
        RawPosting(
            raw_id="raw_tier_a",
            source_platform="free_work",
            external_id="ext_1",
            title="Lead Delivery Coach / AI SDLC & MCP (100% Remote)",
            company="EuroBank Digital",
            location_raw="Europe Remote",
            full_text=(
                "Mission freelance B2B de 12 mois. Télétravail total. TJM 850 - 950 €. "
                "Nous recherchons un Delivery Lead expérimenté pour déployer des workflows agentiques "
                "sur Jira/Confluence et intégrer Model Context Protocol (MCP) pour nos squads agiles."
            ),
            published_at=datetime.now(timezone.utc),
            raw_url="https://example.com/job/1",
        ),
        # Item 2: Permanent non-remote role (Should be rejected by gater)
        RawPosting(
            raw_id="raw_rejected",
            source_platform="generic",
            external_id="ext_2",
            title="Junior Software Engineer (CDI)",
            company="Old Office Ltd",
            location_raw="Paris",
            full_text="Poste en CDI, 100% sur site à Paris. Débutant accepté.",
            published_at=datetime.now(timezone.utc),
            raw_url="https://example.com/job/2",
        ),
        # Item 3: Duplicate of Item 1 (Should be deduplicated)
        RawPosting(
            raw_id="raw_dup",
            source_platform="free_work",
            external_id="ext_3",
            title="Lead Delivery Coach / AI SDLC & MCP (100% Remote)",
            company="EuroBank Digital",
            location_raw="Europe Remote",
            full_text=(
                "Mission freelance B2B de 12 mois. Télétravail total. TJM 850 - 950 €. "
                "Nous recherchons un Delivery Lead expérimenté pour déployer des workflows agentiques "
                "sur Jira/Confluence et intégrer Model Context Protocol (MCP) pour nos squads agiles."
            ),
            published_at=datetime.now(timezone.utc),
            raw_url="https://example.com/job/3_repost",
        ),
    ]

    mock_connector = MockConnector(raw_items)
    orchestrator = RadarOrchestrator(db=db, connectors=[mock_connector])

    report = orchestrator.run_sync(dry_run=True)

    assert report.raw_fetched == 3
    assert report.gated_passed == 2  # Item 1 and Item 3 passed gating
    assert report.deduplicated == 1  # Item 3 was recognized as duplicate of Item 1
    assert report.tier_a_count >= 1
    assert report.alerts_sent >= 1
    assert report.status == "success"

    # Verify persisted in database
    leads = db.get_leads()
    assert len(leads) == 1  # Only 1 unique lead passed gating and deduplication
    saved = leads[0]
    assert saved["title"] == "Lead Delivery Coach / AI SDLC & MCP (100% Remote)"
    assert saved["fit_score"] >= 85
    assert saved["is_high_yield"] == 1
    assert saved["daily_rate_eur"] == 900.0
    assert "MCP" in [s.upper() for s in saved["matched_strengths"]]

    # Verify stats
    stats = db.get_stats()
    assert stats["total_active_contracts"] == 1
    assert stats["tier_a_opportunities"] == 1
    assert stats["high_yield_contracts"] == 1

    if db_path.exists():
        try:
            db_path.unlink()
        except Exception:
            pass
