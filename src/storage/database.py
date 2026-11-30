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
                is_agency BOOLEAN NOT NULL DEFAULT 0,
                agency_name TEXT,
                leverage_data TEXT, -- JSON object
                decision_maker_data TEXT, -- JSON object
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

            CREATE TABLE IF NOT EXISTS user_profiles (
                user_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                headline TEXT NOT NULL,
                location TEXT,
                years_experience TEXT,
                target_industry TEXT DEFAULT 'General',
                preferred_workplace TEXT,
                preferred_contract_types TEXT,
                target_day_rate_eur REAL NOT NULL DEFAULT 700.0,
                target_annual_salary_eur REAL NOT NULL DEFAULT 120000.0,
                target_contract_types TEXT,
                preferred_regions TEXT,
                core_competencies TEXT,
                flagship_achievements TEXT,
                previous_clients_employers TEXT,
                target_personas TEXT,
                raw_cv_text TEXT,
                is_demo BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS user_lead_interactions (
                user_id TEXT NOT NULL,
                posting_id TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                notes TEXT DEFAULT '',
                actual_rate_eur REAL,
                feedback_reason TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (user_id, posting_id)
            );

            CREATE TABLE IF NOT EXISTS telemetry_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_name TEXT NOT NULL,
                user_id TEXT,
                properties TEXT, -- JSON object
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_telemetry_event ON telemetry_events(event_name);
            CREATE INDEX IF NOT EXISTS idx_telemetry_user ON telemetry_events(user_id);
            CREATE INDEX IF NOT EXISTS idx_telemetry_time ON telemetry_events(timestamp);
            """)

            # Migration safety check for existing SQLite databases
            cur = conn.execute("PRAGMA table_info(user_profiles);")
            existing_cols = {row[1] for row in cur.fetchall()}
            if "target_industry" not in existing_cols:
                conn.execute("ALTER TABLE user_profiles ADD COLUMN target_industry TEXT DEFAULT 'General';")
            if "preferred_workplace" not in existing_cols:
                conn.execute("ALTER TABLE user_profiles ADD COLUMN preferred_workplace TEXT;")
            if "preferred_contract_types" not in existing_cols:
                conn.execute("ALTER TABLE user_profiles ADD COLUMN preferred_contract_types TEXT;")
            if "target_annual_salary_eur" not in existing_cols:
                conn.execute("ALTER TABLE user_profiles ADD COLUMN target_annual_salary_eur REAL DEFAULT 120000.0;")

            cur = conn.execute("PRAGMA table_info(contract_leads);")
            lead_cols = {row[1] for row in cur.fetchall()}
            if "is_agency" not in lead_cols:
                conn.execute("ALTER TABLE contract_leads ADD COLUMN is_agency BOOLEAN DEFAULT 0;")
            if "agency_name" not in lead_cols:
                conn.execute("ALTER TABLE contract_leads ADD COLUMN agency_name TEXT;")
            if "leverage_data" not in lead_cols:
                conn.execute("ALTER TABLE contract_leads ADD COLUMN leverage_data TEXT;")
            if "decision_maker_data" not in lead_cols:
                conn.execute("ALTER TABLE contract_leads ADD COLUMN decision_maker_data TEXT;")

            cur = conn.execute("PRAGMA table_info(user_lead_interactions);")
            interaction_cols = {row[1] for row in cur.fetchall()}
            if "notes" not in interaction_cols:
                conn.execute("ALTER TABLE user_lead_interactions ADD COLUMN notes TEXT DEFAULT '';")
            if "actual_rate_eur" not in interaction_cols:
                conn.execute("ALTER TABLE user_lead_interactions ADD COLUMN actual_rate_eur REAL;")
            if "feedback_reason" not in interaction_cols:
                conn.execute("ALTER TABLE user_lead_interactions ADD COLUMN feedback_reason TEXT;")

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
                 published_date, age_days, url, full_description, skills_detected, 
                 is_agency, agency_name, leverage_data, decision_maker_data, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(posting_id) DO UPDATE SET
                    status = excluded.status,
                    age_days = excluded.age_days,
                    daily_rate_eur = COALESCE(excluded.daily_rate_eur, contract_leads.daily_rate_eur),
                    is_high_yield = COALESCE(excluded.is_high_yield, contract_leads.is_high_yield),
                    is_agency = COALESCE(excluded.is_agency, contract_leads.is_agency),
                    agency_name = COALESCE(excluded.agency_name, contract_leads.agency_name),
                    leverage_data = COALESCE(excluded.leverage_data, contract_leads.leverage_data),
                    decision_maker_data = COALESCE(excluded.decision_maker_data, contract_leads.decision_maker_data)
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
                    int(getattr(lead, "is_agency", False)),
                    getattr(lead, "agency_name", None),
                    json.dumps(lead.leverage) if getattr(lead, "leverage", None) else None,
                    json.dumps(lead.decision_maker) if getattr(lead, "decision_maker", None) else None,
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
                if d.get("leverage_data"):
                    try:
                        d["leverage"] = json.loads(d["leverage_data"])
                    except Exception:
                        d["leverage"] = None
                if d.get("decision_maker_data"):
                    try:
                        d["decision_maker"] = json.loads(d["decision_maker_data"])
                    except Exception:
                        d["decision_maker"] = None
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

            # Audited Active Deal Flow: sum of contracts in active progression stages (shortlisted, dispatched, call, won)
            audited_sum = conn.execute(
                """
                SELECT SUM(COALESCE(i.actual_rate_eur, l.daily_rate_eur, 750) * 110)
                FROM user_lead_interactions i
                JOIN contract_leads l ON i.posting_id = l.posting_id
                WHERE i.status IN ('shortlisted', 'dispatched', 'strike_dispatched', 'discovery_call', 'interviewing', 'won')
                """
            ).fetchone()[0]
            audited_deal_flow = round(audited_sum, 0) if audited_sum else 0

            dispatch_count_row = conn.execute(
                """
                SELECT COUNT(*)
                FROM user_lead_interactions
                WHERE status IN ('dispatched', 'strike_dispatched')
                  AND updated_at >= datetime('now', '-7 days')
                """
            ).fetchone()[0]
            weekly_dispatch_count = dispatch_count_row or 0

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
                "pipeline_potential_eur": audited_deal_flow,
                "audited_deal_flow": audited_deal_flow,
                "weekly_dispatch_count": weekly_dispatch_count,
                "alerts_dispatched": alerts_count,
                "avg_daily_rate_eur": avg_rate,
            }

    # ---------------- Multi-Tenant User Workspaces ----------------
    def save_user_profile(self, profile: Any) -> None:
        """Insert or update a candidate user profile."""
        from src.models.user_profile import UserProfile
        if not isinstance(profile, UserProfile):
            profile = UserProfile(**profile)

        personas_data = {k: p.model_dump() for k, p in profile.target_personas.items()}
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO user_profiles
                (user_id, name, headline, location, years_experience, target_industry, preferred_workplace,
                 preferred_contract_types, target_day_rate_eur, target_annual_salary_eur,
                 target_contract_types, preferred_regions, core_competencies,
                 flagship_achievements, previous_clients_employers, target_personas,
                 raw_cv_text, is_demo, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(user_id) DO UPDATE SET
                    name = excluded.name,
                    headline = excluded.headline,
                    location = excluded.location,
                    years_experience = excluded.years_experience,
                    target_industry = excluded.target_industry,
                    preferred_workplace = excluded.preferred_workplace,
                    preferred_contract_types = excluded.preferred_contract_types,
                    target_day_rate_eur = excluded.target_day_rate_eur,
                    target_annual_salary_eur = excluded.target_annual_salary_eur,
                    target_contract_types = excluded.target_contract_types,
                    preferred_regions = excluded.preferred_regions,
                    core_competencies = excluded.core_competencies,
                    flagship_achievements = excluded.flagship_achievements,
                    previous_clients_employers = excluded.previous_clients_employers,
                    target_personas = excluded.target_personas,
                    raw_cv_text = excluded.raw_cv_text,
                    is_demo = excluded.is_demo,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (
                    profile.user_id,
                    profile.name,
                    profile.headline,
                    profile.location,
                    profile.years_experience,
                    profile.target_industry,
                    json.dumps(profile.preferred_workplace),
                    json.dumps(profile.preferred_contract_types),
                    profile.target_day_rate_eur,
                    profile.target_annual_salary_eur,
                    json.dumps(profile.target_contract_types),
                    json.dumps(profile.preferred_regions),
                    json.dumps(profile.core_competencies),
                    json.dumps(profile.flagship_achievements),
                    json.dumps(profile.previous_clients_employers),
                    json.dumps(personas_data),
                    profile.raw_cv_text,
                    int(profile.is_demo),
                ),
            )

    def get_user_profile(self, user_id: str) -> Any | None:
        """Fetch candidate user profile by ID, falling back to demo profiles if needed."""
        from src.models.user_profile import UserProfile, TargetPersona
        from src.evaluator.cv_parser import CVParser

        with self._get_connection() as conn:
            cur = conn.execute("SELECT * FROM user_profiles WHERE user_id = ?", (user_id,))
            row = cur.fetchone()
            if row:
                d = dict(row)
                personas_raw = json.loads(d.get("target_personas") or "{}")
                personas = {k: TargetPersona(**p) for k, p in personas_raw.items()}
                return UserProfile(
                    user_id=d["user_id"],
                    name=d["name"],
                    headline=d["headline"],
                    location=d.get("location") or "Europe / Remote",
                    years_experience=d.get("years_experience") or "10+",
                    target_industry=d.get("target_industry") or "General",
                    preferred_workplace=json.loads(d.get("preferred_workplace") or '["remote", "hybrid", "onsite"]'),
                    preferred_contract_types=json.loads(d.get("preferred_contract_types") or '["contract", "permanent", "interim"]'),
                    target_day_rate_eur=float(d.get("target_day_rate_eur") or 700.0),
                    target_annual_salary_eur=float(d.get("target_annual_salary_eur") or 120000.0),
                    target_contract_types=json.loads(d.get("target_contract_types") or "[]"),
                    preferred_regions=json.loads(d.get("preferred_regions") or "[]"),
                    core_competencies=json.loads(d.get("core_competencies") or "[]"),
                    flagship_achievements=json.loads(d.get("flagship_achievements") or "[]"),
                    previous_clients_employers=json.loads(d.get("previous_clients_employers") or "[]"),
                    target_personas=personas,
                    raw_cv_text=d.get("raw_cv_text") or "",
                    is_demo=bool(d.get("is_demo")),
                )

        demos = CVParser.get_demo_profiles()
        if user_id in demos:
            demo_p = demos[user_id]
            self.save_user_profile(demo_p)
            return demo_p
        return None

    def list_user_profiles(self) -> list[Any]:
        """List all saved candidate profiles."""
        from src.evaluator.cv_parser import CVParser
        demos = CVParser.get_demo_profiles()

        profiles = []
        with self._get_connection() as conn:
            cur = conn.execute("SELECT user_id FROM user_profiles ORDER BY updated_at DESC")
            for r in cur.fetchall():
                p = self.get_user_profile(r["user_id"])
                if p:
                    profiles.append(p)

        if not profiles:
            for demo_p in demos.values():
                self.save_user_profile(demo_p)
                profiles.append(demo_p)

        return profiles

    def update_user_lead_status(
        self,
        user_id: str,
        posting_id: str,
        status: str,
        notes: str = "",
        actual_rate_eur: float | None = None,
        feedback_reason: str | None = None,
    ) -> bool:
        """Update workflow stage and feedback of a lead specifically for this user."""
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO user_lead_interactions (user_id, posting_id, status, notes, actual_rate_eur, feedback_reason, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(user_id, posting_id) DO UPDATE SET
                    status = excluded.status,
                    notes = CASE WHEN excluded.notes != '' THEN excluded.notes ELSE user_lead_interactions.notes END,
                    actual_rate_eur = COALESCE(excluded.actual_rate_eur, user_lead_interactions.actual_rate_eur),
                    feedback_reason = COALESCE(excluded.feedback_reason, user_lead_interactions.feedback_reason),
                    updated_at = CURRENT_TIMESTAMP
                """,
                (user_id, posting_id, status, notes, actual_rate_eur, feedback_reason),
            )
            return True

    def get_user_pipeline(self, user_id: str) -> dict[str, Any]:
        """Aggregate active leads into a Kanban deal pipeline for the candidate with deal telemetry."""
        leads = self.get_user_leads(user_id=user_id, limit=250)
        profile = self.get_user_profile(user_id)
        target_rate = float(profile.target_day_rate_eur if profile else 750.0)

        stages = {
            "discovered": [],
            "shortlisted": [],
            "strike_dispatched": [],
            "discovery_call": [],
            "under_negotiation": [],
            "won": [],
            "archived": [],
        }

        stage_mapping = {
            "active": "discovered",
            "discovered": "discovered",
            "shortlisted": "shortlisted",
            "applied": "strike_dispatched",
            "strike_dispatched": "strike_dispatched",
            "interviewing": "discovery_call",
            "discovery_call": "discovery_call",
            "under_negotiation": "under_negotiation",
            "won": "won",
            "archived": "archived",
            "ghosted": "archived",
            "rejected_bad_fit": "archived",
            "rejected_rate_low": "archived",
        }

        total_pipeline_val = 0.0
        won_arr_val = 0.0

        for lead in leads:
            st = lead.get("status") or "discovered"
            mapped_stage = stage_mapping.get(st, "discovered")

            day_rate = float(lead.get("daily_rate_eur") or target_rate)
            contract_value_6mo = day_rate * 110.0

            lead_card = dict(lead)
            lead_card["contract_value_eur"] = round(contract_value_6mo, 0)
            lead_card["stage"] = mapped_stage

            if mapped_stage in ["shortlisted", "strike_dispatched", "discovery_call", "under_negotiation"]:
                total_pipeline_val += contract_value_6mo
            elif mapped_stage == "won":
                won_arr_val += contract_value_6mo * 2.0

            stages[mapped_stage].append(lead_card)

        return {
            "user_id": user_id,
            "stages": stages,
            "counts": {k: len(v) for k, v in stages.items()},
            "pipeline_potential_eur": round(total_pipeline_val, 0),
            "won_annualized_eur": round(won_arr_val, 0),
            "active_deals_count": sum(len(stages[s]) for s in ["shortlisted", "strike_dispatched", "discovery_call", "under_negotiation"]),
        }

    def get_user_leads(
        self,
        user_id: str,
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
        """Fetch contract leads evaluated dynamically against this candidate's profile."""
        from src.evaluator.dynamic_scorer import DynamicScorer
        profile = self.get_user_profile(user_id) or self.get_user_profile("alaa-roucadi")
        scorer = DynamicScorer(profile)

        raw_leads = self.get_leads(limit=250)
        user_statuses = {}
        with self._get_connection() as conn:
            cur = conn.execute("SELECT posting_id, status FROM user_lead_interactions WHERE user_id = ?", (user_id,))
            for r in cur.fetchall():
                user_statuses[r["posting_id"]] = r["status"]

        results = []
        for l in raw_leads:
            effective_status = user_statuses.get(l["posting_id"], l.get("status", "active"))
            if status and effective_status != status:
                continue

            lead_obj = ContractLead(
                posting_id=l["posting_id"],
                source_platform=l["source_platform"],
                external_id=l["external_id"],
                title=l["title"],
                company=l["company"],
                region=l["region"],
                location_city=l.get("location_city") or "",
                location_raw=l.get("location_raw") or "",
                workplace_type=l.get("workplace_type") or ("remote" if l.get("is_remote") else "onsite"),
                is_remote=bool(l["is_remote"]),
                remote_scope=l.get("remote_scope") or "global",
                is_contract=bool(l["is_contract"]),
                contract_type=l.get("contract_type") or "contract",
                industry_domain=l.get("industry_domain") or "General",
                compensation=Compensation(
                    currency=l.get("currency") or "EUR",
                    daily_rate_eur=l.get("daily_rate_eur"),
                    annual_eur=(l.get("daily_rate_eur") * 220.0) if l.get("daily_rate_eur") else None,
                    is_high_yield=bool(l.get("is_high_yield")),
                    raw_str=l.get("original_rate_str"),
                ),
                published_date=datetime.now(timezone.utc),
                url=l["url"],
                full_description=l.get("full_description", ""),
                skills_detected=l.get("skills_detected", []),
                is_agency=bool(l.get("is_agency", False)),
                agency_name=l.get("agency_name"),
                leverage=l.get("leverage"),
                decision_maker=l.get("decision_maker"),
                status=effective_status,
            )

            evaluation = scorer.evaluate_lead(lead_obj)

            if region and region != "all" and l["region"] != region:
                continue
            if tier and tier != "all" and evaluation.tier != tier:
                continue
            if is_high_yield and not l.get("is_high_yield"):
                continue
            if min_rate is not None and (l.get("daily_rate_eur") or 0.0) < min_rate:
                continue
            if search_query:
                q = search_query.lower()
                blob = f"{l['title']} {l['company']} {l.get('full_description', '')}".lower()
                if q not in blob:
                    continue

            lead_dict = dict(l)
            lead_dict["status"] = effective_status
            lead_dict["fit_score"] = evaluation.fit_score
            lead_dict["tier"] = evaluation.tier
            lead_dict["target_persona"] = evaluation.target_persona
            lead_dict["matched_strengths"] = evaluation.matched_strengths
            lead_dict["outreach_hook"] = evaluation.outreach_hook
            lead_dict["pitch_pack"] = scorer.generate_pitch_pack(lead_dict)

            results.append(lead_dict)

        results.sort(key=lambda x: (x.get("fit_score", 0), x.get("daily_rate_eur") or 0.0), reverse=True)
        return results[offset : offset + limit]

    def get_user_stats(self, user_id: str) -> dict[str, Any]:
        """Telemetry tailored to a specific candidate's profile."""
        leads = self.get_user_leads(user_id=user_id, limit=300)
        tier_a = sum(1 for l in leads if l.get("tier") == "Tier-A")
        tier_b = sum(1 for l in leads if l.get("tier") == "Tier-B")
        high_yield = sum(1 for l in leads if l.get("is_high_yield"))

        regions = {}
        for l in leads:
            r = l.get("region", "global")
            regions[r] = regions.get(r, 0) + 1

        profile = self.get_user_profile(user_id)
        target_rate = profile.target_day_rate_eur if profile else 750.0

        with self._get_connection() as conn:
            audited_sum = conn.execute(
                """
                SELECT SUM(COALESCE(i.actual_rate_eur, l.daily_rate_eur, 750) * 110)
                FROM user_lead_interactions i
                JOIN contract_leads l ON i.posting_id = l.posting_id
                WHERE i.user_id = ?
                  AND i.status IN ('shortlisted', 'dispatched', 'strike_dispatched', 'discovery_call', 'interviewing', 'won')
                """,
                (user_id,),
            ).fetchone()[0]
            audited_deal_flow = round(audited_sum, 0) if audited_sum else 0

            dispatch_count_row = conn.execute(
                """
                SELECT COUNT(*)
                FROM user_lead_interactions
                WHERE user_id = ?
                  AND status IN ('dispatched', 'strike_dispatched')
                  AND updated_at >= datetime('now', '-7 days')
                """,
                (user_id,),
            ).fetchone()[0]
            weekly_dispatch_count = dispatch_count_row or 0

        return {
            "user_id": user_id,
            "candidate_name": profile.name if profile else "Candidate",
            "candidate_headline": profile.headline if profile else "Consultant",
            "total_evaluated_contracts": len(leads),
            "tier_a_opportunities": tier_a,
            "tier_b_opportunities": tier_b,
            "high_yield_contracts": high_yield,
            "switzerland_count": regions.get("switzerland", 0),
            "europe_uk_count": regions.get("europe_uk", 0),
            "gcc_mena_count": regions.get("gcc_mena", 0),
            "global_count": regions.get("global", 0),
            "pipeline_potential_eur": audited_deal_flow,
            "audited_deal_flow": audited_deal_flow,
            "weekly_dispatch_count": weekly_dispatch_count,
            "target_day_rate_eur": target_rate,
        }

    # ---------------- Telemetry Events ----------------
    def record_telemetry_event(
        self,
        event_name: str,
        user_id: str | None = None,
        properties: dict[str, Any] | None = None,
    ) -> int:
        """Persist an auditable client or server telemetry event."""
        props_json = json.dumps(properties or {}, default=str)
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO telemetry_events (event_name, user_id, properties, timestamp)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                """,
                (event_name, user_id, props_json),
            )
            return cur.lastrowid

    def get_telemetry_events(
        self,
        event_name: str | None = None,
        user_id: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Retrieve logged telemetry events for cohort inspection."""
        with self._get_connection() as conn:
            query = "SELECT id, event_name, user_id, properties, timestamp FROM telemetry_events WHERE 1=1"
            params: list[Any] = []
            if event_name:
                query += " AND event_name = ?"
                params.append(event_name)
            if user_id:
                query += " AND user_id = ?"
                params.append(user_id)
            query += " ORDER BY id DESC LIMIT ?"
            params.append(limit)
            cur = conn.execute(query, params)
            rows = cur.fetchall()
            return [
                {
                    "id": r["id"],
                    "event_name": r["event_name"],
                    "user_id": r["user_id"],
                    "properties": json.loads(r["properties"]) if r["properties"] else {},
                    "timestamp": str(r["timestamp"]),
                }
                for r in rows
            ]

    def get_cohort_telemetry(self, event_name: str, since_days: int = 7) -> list[dict[str, Any]]:
        """Retrieve cohort telemetry events occurring within the specified window."""
        with self._get_connection() as conn:
            cur = conn.execute(
                """
                SELECT id, event_name, user_id, properties, timestamp
                FROM telemetry_events
                WHERE event_name = ?
                  AND timestamp >= datetime('now', '-' || ? || ' days')
                ORDER BY id ASC
                """,
                (event_name, since_days),
            )
            return [
                {
                    "id": r["id"],
                    "event_name": r["event_name"],
                    "user_id": r["user_id"],
                    "properties": json.loads(r["properties"]) if r["properties"] else {},
                    "timestamp": str(r["timestamp"]),
                }
                for r in cur.fetchall()
            ]
