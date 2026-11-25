"""SQLite persistence layer for Remote AI Contract Radar."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import settings
from src.models.lead import Compensation, ContractLead, RawPosting
from src.models.evaluation import MatchEvaluation, TelegramAlert, SyncRunReport


class Database:
    """Persistence client for Remote AI Contract Radar (SQLite or Firestore)."""

    def __new__(cls, *args, **kwargs):
        if settings.storage_backend == "firestore":
            from src.storage.firestore_db import FirestoreDatabase
            return FirestoreDatabase()
        return super().__new__(cls)

    def __init__(self, db_path: Path | str | None = None):
        if settings.storage_backend == "firestore":
            return
        self.db_path = Path(db_path or settings.db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_db(self) -> None:
        """Create tables and indexes if they do not exist."""
        with self._get_connection() as conn:
            conn.executescript("""
            CREATE TABLE IF NOT EXISTS raw_postings (
                raw_id TEXT PRIMARY KEY,
                source_platform TEXT NOT NULL,
                external_id TEXT NOT NULL,
                title TEXT NOT NULL,
                company TEXT,
                location_raw TEXT,
                full_text TEXT,
                published_at TIMESTAMP,
                raw_url TEXT,
                ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS contract_leads (
                posting_id TEXT PRIMARY KEY,
                source_platform TEXT NOT NULL,
                external_id TEXT NOT NULL,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                company_domain TEXT,
                region TEXT NOT NULL,
                is_remote BOOLEAN NOT NULL,
                remote_scope TEXT NOT NULL,
                is_contract BOOLEAN NOT NULL,
                contract_type TEXT NOT NULL,
                daily_rate_eur REAL,
                original_rate_str TEXT,
                currency TEXT,
                is_high_yield BOOLEAN NOT NULL DEFAULT 0,
                published_date TIMESTAMP NOT NULL,
                age_days INTEGER NOT NULL,
                url TEXT NOT NULL,
                full_description TEXT,
                skills_detected TEXT, -- JSON array
                status TEXT NOT NULL DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS match_evaluations (
                evaluation_id TEXT PRIMARY KEY,
                posting_id TEXT NOT NULL UNIQUE,
                fit_score INTEGER NOT NULL,
                tier TEXT NOT NULL,
                target_persona TEXT NOT NULL,
                matched_strengths TEXT NOT NULL, -- JSON array
                concerns_or_gaps TEXT NOT NULL, -- JSON array
                outreach_hook TEXT NOT NULL,
                evaluator_model TEXT NOT NULL,
                evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (posting_id) REFERENCES contract_leads(posting_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS alert_history (
                alert_id TEXT PRIMARY KEY,
                posting_id TEXT NOT NULL,
                channel TEXT NOT NULL,
                status TEXT NOT NULL,
                message_payload TEXT NOT NULL,
                sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (posting_id) REFERENCES contract_leads(posting_id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS sync_runs (
                run_id TEXT PRIMARY KEY,
                started_at TIMESTAMP NOT NULL,
                completed_at TIMESTAMP,
                raw_fetched INTEGER DEFAULT 0,
                gated_passed INTEGER DEFAULT 0,
                deduplicated INTEGER DEFAULT 0,
                tier_a_count INTEGER DEFAULT 0,
                tier_b_count INTEGER DEFAULT 0,
                alerts_sent INTEGER DEFAULT 0,
                status TEXT NOT NULL,
                errors TEXT -- JSON array
            );

            CREATE INDEX IF NOT EXISTS idx_leads_region ON contract_leads(region);
            CREATE INDEX IF NOT EXISTS idx_leads_rate ON contract_leads(daily_rate_eur DESC);
            CREATE INDEX IF NOT EXISTS idx_leads_published ON contract_leads(published_date DESC);
            CREATE INDEX IF NOT EXISTS idx_leads_high_yield ON contract_leads(is_high_yield);
            CREATE INDEX IF NOT EXISTS idx_eval_score ON match_evaluations(fit_score DESC);
            CREATE INDEX IF NOT EXISTS idx_eval_tier ON match_evaluations(tier);
            CREATE INDEX IF NOT EXISTS idx_alerts_posting ON alert_history(posting_id);
            """)

    # ---------------- Raw Postings ----------------
    def save_raw_posting(self, raw: RawPosting) -> None:
        """Insert or ignore a raw posting."""
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO raw_postings 
                (raw_id, source_platform, external_id, title, company, location_raw, full_text, published_at, raw_url, ingested_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    raw.raw_id,
                    raw.source_platform,
                    raw.external_id,
                    raw.title,
                    raw.company,
                    raw.location_raw,
                    raw.full_text,
                    raw.published_at.isoformat(),
                    raw.raw_url,
                    raw.ingested_at.isoformat(),
                ),
            )

    # ---------------- Contract Leads ----------------
    def save_lead(self, lead: ContractLead) -> bool:
        """Insert or update a contract lead. Returns True if newly inserted."""
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT posting_id FROM contract_leads WHERE posting_id = ?", (lead.posting_id,))
            exists = cur.fetchone() is not None

            cur.execute(
                """
                INSERT INTO contract_leads
                (posting_id, source_platform, external_id, title, company, company_domain,
                 region, is_remote, remote_scope, is_contract, contract_type,
                 daily_rate_eur, original_rate_str, currency, is_high_yield,
                 published_date, age_days, url, full_description, skills_detected, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(posting_id) DO UPDATE SET
                    status = excluded.status,
                    age_days = excluded.age_days,
                    daily_rate_eur = COALESCE(excluded.daily_rate_eur, contract_leads.daily_rate_eur),
                    is_high_yield = COALESCE(excluded.is_high_yield, contract_leads.is_high_yield)
                """,
                (
                    lead.posting_id,
                    lead.source_platform,
                    lead.external_id,
                    lead.title,
                    lead.company,
                    lead.company_domain,
                    lead.region,
                    int(lead.is_remote),
                    lead.remote_scope,
                    int(lead.is_contract),
                    lead.contract_type,
                    lead.compensation.daily_rate_eur,
                    lead.compensation.raw_str,
                    lead.compensation.currency,
                    int(lead.compensation.is_high_yield),
                    lead.published_date.isoformat(),
                    lead.age_days,
                    lead.url,
                    lead.full_description,
                    json.dumps(lead.skills_detected),
                    lead.status,
                    lead.created_at.isoformat(),
                ),
            )
            return not exists

    def lead_exists(self, posting_id: str) -> bool:
        """Check if posting_id already exists."""
        with self._get_connection() as conn:
            cur = conn.execute("SELECT 1 FROM contract_leads WHERE posting_id = ?", (posting_id,))
            return cur.fetchone() is not None

    def update_lead_status(self, posting_id: str, status: str) -> bool:
        """Update workflow status of a contract lead (active, shortlisted, applied, interviewing, archived)."""
        valid_statuses = {"active", "shortlisted", "applied", "interviewing", "archived"}
        if status not in valid_statuses:
            status = "active"
        with self._get_connection() as conn:
            cur = conn.execute(
                "UPDATE contract_leads SET status = ? WHERE posting_id = ?",
                (status, posting_id),
            )
            return cur.rowcount > 0

    def get_lead(self, posting_id: str) -> dict[str, Any] | None:
        """Fetch lead with evaluation details."""
        with self._get_connection() as conn:
            cur = conn.execute(
                """
                SELECT l.*, e.fit_score, e.tier, e.target_persona, 
                       e.matched_strengths, e.concerns_or_gaps, e.outreach_hook, e.evaluator_model
                FROM contract_leads l
                LEFT JOIN match_evaluations e ON l.posting_id = e.posting_id
                WHERE l.posting_id = ?
                """,
                (posting_id,),
            )
            row = cur.fetchone()
            if not row:
                return None
            d = dict(row)
            d["skills_detected"] = json.loads(d["skills_detected"] or "[]")
            if d.get("matched_strengths"):
                d["matched_strengths"] = json.loads(d["matched_strengths"])
            if d.get("concerns_or_gaps"):
                d["concerns_or_gaps"] = json.loads(d["concerns_or_gaps"])
            return d

    # ---------------- Evaluations ----------------
    def save_evaluation(self, eval_res: MatchEvaluation) -> None:
        """Save or update semantic match evaluation."""
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO match_evaluations
                (evaluation_id, posting_id, fit_score, tier, target_persona,
                 matched_strengths, concerns_or_gaps, outreach_hook, evaluator_model, evaluated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(posting_id) DO UPDATE SET
                    fit_score = excluded.fit_score,
                    tier = excluded.tier,
                    target_persona = excluded.target_persona,
                    matched_strengths = excluded.matched_strengths,
                    concerns_or_gaps = excluded.concerns_or_gaps,
                    outreach_hook = excluded.outreach_hook,
                    evaluator_model = excluded.evaluator_model,
                    evaluated_at = excluded.evaluated_at
                """,
                (
                    eval_res.evaluation_id,
                    eval_res.posting_id,
                    eval_res.fit_score,
                    eval_res.tier,
                    eval_res.target_persona,
                    json.dumps(eval_res.matched_strengths),
                    json.dumps(eval_res.concerns_or_gaps),
                    eval_res.outreach_hook,
                    eval_res.evaluator_model,
                    eval_res.evaluated_at.isoformat(),
                ),
            )

    # ---------------- Alerts ----------------
    def is_alerted(self, posting_id: str, channel: str = "telegram") -> bool:
        """Check if an alert was already sent for this posting."""
        with self._get_connection() as conn:
            cur = conn.execute(
                "SELECT 1 FROM alert_history WHERE posting_id = ? AND channel = ? AND status = 'sent'",
                (posting_id, channel),
            )
            return cur.fetchone() is not None

    def record_alert(self, alert: TelegramAlert) -> None:
        """Record alert dispatch history."""
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO alert_history
                (alert_id, posting_id, channel, status, message_payload, sent_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    alert.alert_id,
                    alert.posting_id,
                    alert.channel,
                    alert.status,
                    alert.message_payload,
                    alert.sent_at.isoformat(),
                ),
            )

    # ---------------- Sync Runs ----------------
    def record_sync_run(self, run: SyncRunReport) -> None:
        """Save sync run telemetry."""
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO sync_runs
                (run_id, started_at, completed_at, raw_fetched, gated_passed, deduplicated,
                 tier_a_count, tier_b_count, alerts_sent, status, errors)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(run_id) DO UPDATE SET
                    completed_at = excluded.completed_at,
                    raw_fetched = excluded.raw_fetched,
                    gated_passed = excluded.gated_passed,
                    deduplicated = excluded.deduplicated,
                    tier_a_count = excluded.tier_a_count,
                    tier_b_count = excluded.tier_b_count,
                    alerts_sent = excluded.alerts_sent,
                    status = excluded.status,
                    errors = excluded.errors
                """,
                (
                    run.run_id,
                    run.started_at.isoformat(),
                    run.completed_at.isoformat() if run.completed_at else None,
                    run.raw_fetched,
                    run.gated_passed,
                    run.deduplicated,
                    run.tier_a_count,
                    run.tier_b_count,
                    run.alerts_sent,
                    run.status,
                    json.dumps(run.errors),
                ),
            )

    # ---------------- Search & Listing ----------------
    def get_leads(
        self,
        region: str | None = None,
        tier: str | None = None,
        is_high_yield: bool | None = None,
        min_rate: float | None = None,
        persona: str | None = None,
        status: str | None = None,
        search_query: str | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict[str, Any]]:
        """Query contract leads with evaluation details and flexible filtering."""
        query = """
            SELECT l.*, e.fit_score, e.tier, e.target_persona, 
                   e.matched_strengths, e.concerns_or_gaps, e.outreach_hook
            FROM contract_leads l
            LEFT JOIN match_evaluations e ON l.posting_id = e.posting_id
            WHERE 1=1
        """
        params: list[Any] = []

        if status and status != "all":
            query += " AND l.status = ?"
            params.append(status)
        elif status != "all":
            query += " AND l.status != 'archived'"

        if region and region != "all":
            query += " AND l.region = ?"
            params.append(region)

        if tier and tier != "all":
            query += " AND e.tier = ?"
            params.append(tier)

        if is_high_yield is not None:
            query += " AND l.is_high_yield = ?"
            params.append(1 if is_high_yield else 0)

        if min_rate is not None:
            query += " AND l.daily_rate_eur >= ?"
            params.append(min_rate)

        if persona and persona != "all":
            query += " AND e.target_persona = ?"
            params.append(persona)

        if search_query:
            term = f"%{search_query.lower()}%"
            query += " AND (LOWER(l.title) LIKE ? OR LOWER(l.company) LIKE ? OR LOWER(l.full_description) LIKE ?)"
            params.extend([term, term, term])

        # Priority sorting: High yield first, then fit score, then publication date
        query += """
            ORDER BY 
                l.is_high_yield DESC,
                COALESCE(e.fit_score, 0) DESC,
                COALESCE(l.daily_rate_eur, 0) DESC,
                l.published_date DESC
            LIMIT ? OFFSET ?
        """
        params.extend([limit, offset])

        with self._get_connection() as conn:
            cur = conn.execute(query, params)
            rows = []
            for r in cur.fetchall():
                d = dict(r)
                d["skills_detected"] = json.loads(d["skills_detected"] or "[]")
                d["matched_strengths"] = json.loads(d["matched_strengths"] or "[]")
                d["concerns_or_gaps"] = json.loads(d["concerns_or_gaps"] or "[]")
                rows.append(d)
            return rows

    def get_stats(self) -> dict[str, Any]:
        """Aggregate telemetry for dashboard header and reporting."""
        with self._get_connection() as conn:
            total_active = conn.execute("SELECT COUNT(*) FROM contract_leads WHERE status = 'active'").fetchone()[0]
            high_yield_count = conn.execute(
                "SELECT COUNT(*) FROM contract_leads WHERE status = 'active' AND is_high_yield = 1"
            ).fetchone()[0]
            tier_a_count = conn.execute(
                """
                SELECT COUNT(*) FROM contract_leads l 
                JOIN match_evaluations e ON l.posting_id = e.posting_id 
                WHERE l.status = 'active' AND e.tier = 'Tier-A'
                """
            ).fetchone()[0]
            tier_b_count = conn.execute(
                """
                SELECT COUNT(*) FROM contract_leads l 
                JOIN match_evaluations e ON l.posting_id = e.posting_id 
                WHERE l.status = 'active' AND e.tier = 'Tier-B'
                """
            ).fetchone()[0]
            europe_count = conn.execute("SELECT COUNT(*) FROM contract_leads WHERE region = 'europe_uk'").fetchone()[0]
            switzerland_count = conn.execute("SELECT COUNT(*) FROM contract_leads WHERE region = 'switzerland'").fetchone()[0]
            gcc_count = conn.execute("SELECT COUNT(*) FROM contract_leads WHERE region = 'gcc_mena'").fetchone()[0]
            global_count = conn.execute("SELECT COUNT(*) FROM contract_leads WHERE region = 'global'").fetchone()[0]
            alerts_count = conn.execute("SELECT COUNT(*) FROM alert_history WHERE status = 'sent'").fetchone()[0]

            avg_rate_row = conn.execute(
                "SELECT AVG(daily_rate_eur) FROM contract_leads WHERE daily_rate_eur IS NOT NULL AND daily_rate_eur > 0"
            ).fetchone()[0]
            avg_rate = round(avg_rate_row, 1) if avg_rate_row else 0.0

            shortlisted_count = conn.execute(
                "SELECT COUNT(*) FROM contract_leads WHERE status = 'shortlisted'"
            ).fetchone()[0]
            applied_count = conn.execute(
                "SELECT COUNT(*) FROM contract_leads WHERE status = 'applied'"
            ).fetchone()[0]

            # Estimated Gross Pipeline Value: sum of 6-month contracts (110 billable days) for all high-yield contracts
            pipeline_sum = conn.execute(
                "SELECT SUM(COALESCE(daily_rate_eur, 750) * 110) FROM contract_leads WHERE status != 'archived' AND is_high_yield = 1"
            ).fetchone()[0]
            pipeline_value = round(pipeline_sum, 0) if pipeline_sum else 0

            return {
                "total_active_contracts": total_active,
                "high_yield_contracts": high_yield_count,
                "tier_a_opportunities": tier_a_count,
                "tier_b_opportunities": tier_b_count,
                "switzerland_count": switzerland_count,
                "europe_uk_count": europe_count,
                "gcc_mena_count": gcc_count,
                "global_count": global_count,
                "shortlisted_count": shortlisted_count,
                "applied_count": applied_count,
                "pipeline_potential_eur": pipeline_value,
                "alerts_dispatched": alerts_count,
                "avg_daily_rate_eur": avg_rate,
            }
