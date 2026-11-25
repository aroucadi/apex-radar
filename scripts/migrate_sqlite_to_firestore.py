"""Migrate all SQLite leads and evaluations into Google Cloud Firestore apex-radar-db."""

import json
import logging
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from google.cloud import firestore

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

PROJECT_ID = "vyra-509011"
DATABASE_ID = "apex-radar-db"
SQLITE_DB = Path(__file__).resolve().parent.parent / "data" / "radar.db"


def migrate():
    if not SQLITE_DB.exists():
        logger.error(f"SQLite DB not found at {SQLITE_DB}")
        return

    logger.info(f"Connecting to Firestore {PROJECT_ID}/{DATABASE_ID}...")
    fs = firestore.Client(project=PROJECT_ID, database=DATABASE_ID)
    
    col_leads = fs.collection("apex_radar_leads")
    col_evals = fs.collection("apex_radar_evaluations")
    col_alerts = fs.collection("apex_radar_alerts")

    logger.info(f"Opening SQLite database at {SQLITE_DB}...")
    conn = sqlite3.connect(str(SQLITE_DB))
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # 1. Migrate leads
    cur.execute("SELECT * FROM contract_leads")
    leads = cur.fetchall()
    logger.info(f"Migrating {len(leads)} contract leads to Firestore...")
    
    lead_count = 0
    batch = fs.batch()
    for row in leads:
        d = dict(row)
        posting_id = d["posting_id"]
        skills = json.loads(d["skills_detected"] or "[]")
        doc_data = {
            "posting_id": posting_id,
            "source_platform": d["source_platform"],
            "external_id": d["external_id"],
            "title": d["title"],
            "company": d["company"],
            "company_domain": d["company_domain"],
            "region": d["region"],
            "is_remote": bool(d["is_remote"]),
            "remote_scope": d["remote_scope"],
            "is_contract": bool(d["is_contract"]),
            "contract_type": d["contract_type"],
            "daily_rate_eur": d["daily_rate_eur"],
            "original_rate_str": d["original_rate_str"],
            "currency": d["currency"],
            "is_high_yield": bool(d["is_high_yield"]),
            "published_date": d["published_date"],
            "age_days": d["age_days"],
            "url": d["url"],
            "full_description": d["full_description"],
            "skills_detected": skills,
            "status": d["status"],
            "created_at": d["created_at"],
        }
        batch.set(col_leads.document(posting_id), doc_data)
        lead_count += 1
        if lead_count % 400 == 0:
            batch.commit()
            batch = fs.batch()
    batch.commit()
    logger.info(f"Successfully migrated {lead_count} leads.")

    # 2. Migrate evaluations
    cur.execute("SELECT * FROM match_evaluations")
    evals = cur.fetchall()
    logger.info(f"Migrating {len(evals)} match evaluations to Firestore...")
    
    eval_count = 0
    batch = fs.batch()
    for row in evals:
        d = dict(row)
        posting_id = d["posting_id"]
        strengths = json.loads(d["matched_strengths"] or "[]")
        gaps = json.loads(d["concerns_or_gaps"] or "[]")
        eval_data = {
            "evaluation_id": d["evaluation_id"],
            "posting_id": posting_id,
            "fit_score": d["fit_score"],
            "tier": d["tier"],
            "target_persona": d["target_persona"],
            "matched_strengths": strengths,
            "concerns_or_gaps": gaps,
            "outreach_hook": d["outreach_hook"],
            "evaluator_model": d["evaluator_model"],
            "evaluated_at": d["evaluated_at"],
        }
        batch.set(col_evals.document(posting_id), eval_data)
        eval_count += 1
        if eval_count % 400 == 0:
            batch.commit()
            batch = fs.batch()
    batch.commit()
    logger.info(f"Successfully migrated {eval_count} evaluations.")

    # 3. Migrate alert history
    cur.execute("SELECT * FROM alert_history")
    alerts = cur.fetchall()
    logger.info(f"Migrating {len(alerts)} alert records to Firestore...")
    batch = fs.batch()
    for row in alerts:
        d = dict(row)
        alert_data = {
            "alert_id": d["alert_id"],
            "posting_id": d["posting_id"],
            "channel": d["channel"],
            "status": d["status"],
            "message_payload": d["message_payload"],
            "sent_at": d["sent_at"],
        }
        batch.set(col_alerts.document(d["alert_id"]), alert_data)
    batch.commit()

    conn.close()
    logger.info("Migration to Firestore apex-radar-db completed successfully!")


if __name__ == "__main__":
    migrate()
