"""Database & Firestore Rate Normalization Repair Utility.

Fixes malformed Swiss salary strings ('000 concatenated onto full integers)
and re-computes daily_rate_eur using standard 220 working days/yr.
"""

import logging
import re
import sqlite3
from pathlib import Path

from src.config import settings
from src.pipeline.normalizer import CompensationNormalizer

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def repair_sqlite(db_path: Path | str | None = None) -> int:
    path = Path(db_path or settings.db_path)
    if not path.exists():
        logger.info(f"SQLite DB not found at {path}, skipping.")
        return 0

    norm = CompensationNormalizer()
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("SELECT posting_id, company, full_description FROM contract_leads")
    rows = c.fetchall()

    updated = 0
    for r in rows:
        desc = r["full_description"] or ""
        if "'000 / year" in desc or "000'000" in desc or "Rate: CHF 1100" in desc or "Rate: CHF 1000" in desc:
            # Clean duplicate '000 on full integers (e.g. 110000'000 -> 110000)
            cleaned_desc = re.sub(r"(\d{4,6})'000\b", r"\1", desc)
            # Reformat as clean Swiss format: 110'000
            def fmt_swiss(m: re.Match) -> str:
                val = int(m.group(1))
                return f"{val:,}".replace(",", "'")
            cleaned_desc = re.sub(r"\b(\d{5,6})\b", fmt_swiss, cleaned_desc)

            comp = norm.extract_and_normalize(cleaned_desc)
            c.execute(
                """
                UPDATE contract_leads
                SET full_description = ?, daily_rate_eur = ?, original_rate_str = ?, is_high_yield = ?
                WHERE posting_id = ?
                """,
                (
                    cleaned_desc,
                    comp.daily_rate_eur,
                    comp.raw_str,
                    1 if comp.is_high_yield else 0,
                    r["posting_id"],
                ),
            )
            updated += 1
            logger.info(f"SQLite updated {r['company']}: rate=€{comp.daily_rate_eur}/d, raw='{comp.raw_str}', high_yield={comp.is_high_yield}")

    conn.commit()
    conn.close()
    logger.info(f"SQLite repair complete. {updated} rows updated.")
    return updated


def repair_firestore(project_id: str = "vyra-509011", database: str = "apex-radar-db") -> int:
    try:
        from google.cloud import firestore
        client = firestore.Client(project=project_id, database=database)
    except Exception as e:
        logger.warning(f"Could not connect to Firestore ({e}), skipping.")
        return 0

    norm = CompensationNormalizer()
    col = client.collection("apex_radar_leads")
    docs = list(col.stream())

    updated = 0
    for doc in docs:
        d = doc.to_dict()
        desc = d.get("full_description") or ""
        company = d.get("company", "")
        if "'000 / year" in desc or "000'000" in desc or "Rate: CHF 1100" in (d.get("original_rate_str") or "") or "Rate: CHF 1000" in (d.get("original_rate_str") or ""):
            cleaned_desc = re.sub(r"(\d{4,6})'000\b", r"\1", desc)
            def fmt_swiss(m: re.Match) -> str:
                val = int(m.group(1))
                return f"{val:,}".replace(",", "'")
            cleaned_desc = re.sub(r"\b(\d{5,6})\b", fmt_swiss, cleaned_desc)

            comp = norm.extract_and_normalize(cleaned_desc)
            doc.reference.update({
                "full_description": cleaned_desc,
                "daily_rate_eur": comp.daily_rate_eur,
                "original_rate_str": comp.raw_str,
                "is_high_yield": bool(comp.is_high_yield),
            })
            updated += 1
            logger.info(f"Firestore updated {company}: rate=€{comp.daily_rate_eur}/d, raw='{comp.raw_str}', high_yield={comp.is_high_yield}")

    logger.info(f"Firestore repair complete. {updated} documents updated.")
    return updated


if __name__ == "__main__":
    repair_sqlite()
    repair_firestore()
