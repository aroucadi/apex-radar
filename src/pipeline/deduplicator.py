"""Deduplication and Staleness Defense Module."""

import hashlib
import re
from datetime import datetime, timezone
from src.config import settings
from src.storage.database import Database


class Deduplicator:
    """Generates canonical SHA-256 fingerprints and detects duplicate or stale postings."""

    def __init__(self, db: Database | None = None):
        self.db = db

    @staticmethod
    def fold(text: str) -> str:
        """Normalize whitespace, case, and special punctuation for stable hashing."""
        if not text:
            return ""
        s = text.lower().strip()
        # Normalize common umlauts / accents
        for a, b in [("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss"), ("é", "e"), ("è", "e"), ("ê", "e")]:
            s = s.replace(a, b)
        s = re.sub(r"\s+", " ", s)
        s = re.sub(r"[^\w\s]", "", s)
        return s.strip()

    def generate_posting_id(self, title: str, company: str, description: str) -> str:
        """Create deterministic SHA-256 hash across title, company, and leading description."""
        t_norm = self.fold(title)
        c_norm = self.fold(company)
        d_norm = self.fold(description[:300])

        canonical = f"{t_norm}|{c_norm}|{d_norm}"
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def is_stale(self, published_date: datetime) -> tuple[bool, int]:
        """Check if posting is older than the staleness threshold."""
        now = datetime.now(timezone.utc)
        if published_date.tzinfo is None:
            published_date = published_date.replace(tzinfo=timezone.utc)
        age_days = max(0, (now - published_date).days)
        is_stale_flag = age_days > settings.staleness_max_days
        return is_stale_flag, age_days

    def is_duplicate(self, posting_id: str) -> bool:
        """Check if posting already exists in persistent database."""
        if self.db is None:
            return False
        return self.db.lead_exists(posting_id)
