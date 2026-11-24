"""Tests for deduplication and staleness detection."""

from datetime import datetime, timezone, timedelta
from src.pipeline.deduplicator import Deduplicator


def test_fingerprint_normalization():
    dedup = Deduplicator()
    # Varying casing, whitespace, and punctuation
    hash1 = dedup.generate_posting_id(
        "Lead Delivery Coach (AI)",
        "Fintech Corp.",
        "We need a senior lead to drive our AI adoption and agile flow..."
    )
    hash2 = dedup.generate_posting_id(
        "  lead delivery coach ai  ",
        "fintech corp",
        "We need a senior lead to drive our ai adoption and agile flow..."
    )
    assert hash1 == hash2


def test_staleness_detection():
    dedup = Deduplicator()
    fresh_date = datetime.now(timezone.utc) - timedelta(days=5)
    is_stale, age = dedup.is_stale(fresh_date)
    assert is_stale is False
    assert age == 5

    old_date = datetime.now(timezone.utc) - timedelta(days=45)
    is_stale_old, age_old = dedup.is_stale(old_date)
    assert is_stale_old is True
    assert age_old == 45
