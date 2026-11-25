"""Google Cloud Firestore persistence adapter for Apex Radar."""

import logging
from datetime import datetime, timezone
from typing import Any

from google.cloud import firestore
from src.config import settings
from src.models.evaluation import MatchEvaluation, SyncRunReport, TelegramAlert
from src.models.lead import ContractLead, RawPosting

logger = logging.getLogger(__name__)


class FirestoreDatabase:
    """Production Firestore client for Apex Radar persistence in apex-radar-db."""

    def __init__(self, project_id: str | None = None, database_id: str | None = None):
        self.project_id = project_id or settings.gcp_project_id
        self.database_id = database_id or settings.firestore_database
        self.client = firestore.Client(project=self.project_id, database=self.database_id)
        self.col_leads = self.client.collection("apex_radar_leads")
        self.col_evaluations = self.client.collection("apex_radar_evaluations")
        self.col_alerts = self.client.collection("apex_radar_alerts")
        self.col_sync_runs = self.client.collection("apex_radar_sync_runs")
        self.col_raw = self.client.collection("apex_radar_raw_postings")

    # ---------------- Raw Postings ----------------
    def save_raw_posting(self, raw: RawPosting) -> None:
        """Insert or update a raw posting."""
        doc_ref = self.col_raw.document(raw.raw_id)
        doc_ref.set({
            "raw_id": raw.raw_id,
            "source_platform": raw.source_platform,
            "external_id": raw.external_id,
            "title": raw.title,
            "company": raw.company,
            "location_raw": raw.location_raw,
            "full_text": raw.full_text,
            "published_at": raw.published_at.isoformat() if hasattr(raw.published_at, "isoformat") else str(raw.published_at),
            "raw_url": raw.raw_url,
            "ingested_at": raw.ingested_at.isoformat() if hasattr(raw.ingested_at, "isoformat") else str(raw.ingested_at),
        })

    # ---------------- Contract Leads ----------------
    def save_lead(self, lead: ContractLead) -> bool:
        """Insert or update a contract lead. Returns True if newly inserted."""
        doc_ref = self.col_leads.document(lead.posting_id)
        doc = doc_ref.get()
        exists = doc.exists

        lead_data = {
            "posting_id": lead.posting_id,
            "source_platform": lead.source_platform,
            "external_id": lead.external_id,
            "title": lead.title,
            "company": lead.company,
            "company_domain": lead.company_domain,
            "region": lead.region,
            "is_remote": bool(lead.is_remote),
            "remote_scope": lead.remote_scope,
            "is_contract": bool(lead.is_contract),
            "contract_type": lead.contract_type,
            "daily_rate_eur": lead.compensation.daily_rate_eur,
            "original_rate_str": lead.compensation.raw_str,
            "currency": lead.compensation.currency,
            "is_high_yield": bool(lead.compensation.is_high_yield),
            "published_date": lead.published_date.isoformat() if hasattr(lead.published_date, "isoformat") else str(lead.published_date),
            "age_days": lead.age_days,
            "url": lead.url,
            "full_description": lead.full_description,
            "skills_detected": lead.skills_detected or [],
            "status": lead.status,
            "created_at": lead.created_at.isoformat() if hasattr(lead.created_at, "isoformat") else str(lead.created_at),
        }

        if exists:
            # Preserve existing status if modified
            prev_data = doc.to_dict() or {}
            if prev_data.get("status") in {"shortlisted", "applied", "interviewing", "archived"}:
                lead_data["status"] = prev_data["status"]
            doc_ref.update(lead_data)
        else:
            doc_ref.set(lead_data)

        return not exists

    def lead_exists(self, posting_id: str) -> bool:
        """Check if posting_id already exists."""
        return self.col_leads.document(posting_id).get().exists

    def update_lead_status(self, posting_id: str, status: str) -> bool:
        """Update workflow status of a contract lead."""
        valid_statuses = {"active", "shortlisted", "applied", "interviewing", "archived"}
        if status not in valid_statuses:
            status = "active"
        doc_ref = self.col_leads.document(posting_id)
        if not doc_ref.get().exists:
            return False
        doc_ref.update({"status": status})
        return True

    def get_lead(self, posting_id: str) -> dict[str, Any] | None:
        """Fetch lead with evaluation details."""
        lead_doc = self.col_leads.document(posting_id).get()
        if not lead_doc.exists:
            return None
        d = lead_doc.to_dict() or {}
        
        # Attach evaluation if available
        eval_doc = self.col_evaluations.document(posting_id).get()
        if eval_doc.exists:
            ed = eval_doc.to_dict() or {}
            d.update({
                "fit_score": ed.get("fit_score", 50),
                "tier": ed.get("tier", "Tier-C"),
                "target_persona": ed.get("target_persona", "AI Delivery Lead"),
                "matched_strengths": ed.get("matched_strengths", []),
                "concerns_or_gaps": ed.get("concerns_or_gaps", []),
                "outreach_hook": ed.get("outreach_hook", ""),
                "evaluator_model": ed.get("evaluator_model", "gemini"),
            })
        else:
            d.setdefault("fit_score", 50)
            d.setdefault("tier", "Tier-C")
            d.setdefault("target_persona", "AI Delivery Lead")
            d.setdefault("matched_strengths", [])
            d.setdefault("concerns_or_gaps", [])
            d.setdefault("outreach_hook", "")
        return d

    # ---------------- Evaluations ----------------
    def save_evaluation(self, eval_res: MatchEvaluation) -> None:
        """Save semantic match evaluation."""
        doc_ref = self.col_evaluations.document(eval_res.posting_id)
        doc_ref.set({
            "evaluation_id": eval_res.evaluation_id,
            "posting_id": eval_res.posting_id,
            "fit_score": eval_res.fit_score,
            "tier": eval_res.tier,
            "target_persona": eval_res.target_persona,
            "matched_strengths": eval_res.matched_strengths or [],
            "concerns_or_gaps": eval_res.concerns_or_gaps or [],
            "outreach_hook": eval_res.outreach_hook,
            "evaluator_model": eval_res.evaluator_model,
            "evaluated_at": eval_res.evaluated_at.isoformat() if hasattr(eval_res.evaluated_at, "isoformat") else str(eval_res.evaluated_at),
        })

    # ---------------- Alerts ----------------
    def is_alerted(self, posting_id: str, channel: str = "telegram") -> bool:
        """Check if an alert was already sent for this posting."""
        query = (
            self.col_alerts
            .where("posting_id", "==", posting_id)
            .where("channel", "==", channel)
            .where("status", "==", "sent")
            .limit(1)
        )
        return len(list(query.stream())) > 0

    def record_alert(self, alert: TelegramAlert) -> None:
        """Record alert dispatch history."""
        self.col_alerts.document(alert.alert_id).set({
            "alert_id": alert.alert_id,
            "posting_id": alert.posting_id,
            "channel": alert.channel,
            "status": alert.status,
            "message_payload": alert.message_payload,
            "sent_at": alert.sent_at.isoformat() if hasattr(alert.sent_at, "isoformat") else str(alert.sent_at),
        })

    # ---------------- Sync Runs ----------------
    def record_sync_run(self, run: SyncRunReport) -> None:
        """Save sync run telemetry."""
        self.col_sync_runs.document(run.run_id).set({
            "run_id": run.run_id,
            "started_at": run.started_at.isoformat() if hasattr(run.started_at, "isoformat") else str(run.started_at),
            "completed_at": run.completed_at.isoformat() if run.completed_at and hasattr(run.completed_at, "isoformat") else None,
            "raw_fetched": run.raw_fetched,
            "gated_passed": run.gated_passed,
            "deduplicated": run.deduplicated,
            "tier_a_count": run.tier_a_count,
            "tier_b_count": run.tier_b_count,
            "alerts_sent": run.alerts_sent,
            "status": run.status,
            "errors": run.errors or [],
        })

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
        """Query contract leads with evaluation details and filtering."""
        # Stream leads from collection
        leads_stream = self.col_leads.stream()
        results: list[dict[str, Any]] = []

        # Cache evaluations for fast in-memory join
        eval_dict = {}
        for edoc in self.col_evaluations.stream():
            eval_dict[edoc.id] = edoc.to_dict()

        for doc in leads_stream:
            data = doc.to_dict()
            posting_id = doc.id
            ed = eval_dict.get(posting_id, {})

            lead_item = dict(data)
            lead_item["fit_score"] = ed.get("fit_score", 50)
            lead_item["tier"] = ed.get("tier", "Tier-C")
            lead_item["target_persona"] = ed.get("target_persona", "AI Delivery Lead")
            lead_item["matched_strengths"] = ed.get("matched_strengths", [])
            lead_item["concerns_or_gaps"] = ed.get("concerns_or_gaps", [])
            lead_item["outreach_hook"] = ed.get("outreach_hook", "")

            # Apply filters
            if region and lead_item.get("region") != region:
                continue
            if tier and lead_item.get("tier") != tier:
                continue
            if is_high_yield and not lead_item.get("is_high_yield"):
                continue
            if min_rate is not None:
                rate = lead_item.get("daily_rate_eur") or 0.0
                if rate < min_rate:
                    continue
            if persona and lead_item.get("target_persona") != persona:
                continue
            if status and lead_item.get("status") != status:
                continue
            if search_query:
                q = search_query.lower()
                text_blob = f"{lead_item.get('title', '')} {lead_item.get('company', '')} {lead_item.get('full_description', '')}".lower()
                if q not in text_blob:
                    continue

            results.append(lead_item)

        # Sort: priority to daily_rate_eur descending, then fit_score descending
        results.sort(
            key=lambda x: (x.get("daily_rate_eur") or 0.0, x.get("fit_score") or 0),
            reverse=True,
        )

        return results[offset : offset + limit]

    # ---------------- Telemetry & Stats ----------------
    def get_stats(self) -> dict[str, Any]:
        """Calculate overall portfolio and pipeline health metrics."""
        leads = list(self.col_leads.stream())
        evals = {e.id: e.to_dict() for e in self.col_evaluations.stream()}
        alerts = list(self.col_alerts.stream())

        total = 0
        high_yield = 0
        tier_a = 0
        tier_b = 0
        regions = {"switzerland": 0, "europe_uk": 0, "gcc_mena": 0, "global": 0}
        statuses = {"shortlisted": 0, "applied": 0}
        total_rate = 0.0
        rate_count = 0
        total_pipeline_val = 0.0

        for doc in leads:
            d = doc.to_dict()
            status = d.get("status", "active")
            if status == "archived":
                continue

            total += 1
            if d.get("is_high_yield"):
                high_yield += 1

            reg = d.get("region", "global")
            regions[reg] = regions.get(reg, 0) + 1

            if status in statuses:
                statuses[status] += 1

            daily_rate = d.get("daily_rate_eur")
            if daily_rate and daily_rate > 0:
                total_rate += daily_rate
                rate_count += 1
                total_pipeline_val += daily_rate * 110.0

            ed = evals.get(doc.id, {})
            t = ed.get("tier")
            if t == "Tier-A":
                tier_a += 1
            elif t == "Tier-B":
                tier_b += 1

        avg_rate = round(total_rate / rate_count, 1) if rate_count else 0.0

        return {
            "total_active_contracts": total,
            "high_yield_contracts": high_yield,
            "tier_a_opportunities": tier_a,
            "tier_b_opportunities": tier_b,
            "switzerland_count": regions.get("switzerland", 0),
            "europe_uk_count": regions.get("europe_uk", 0),
            "gcc_mena_count": regions.get("gcc_mena", 0),
            "global_count": regions.get("global", 0),
            "shortlisted_count": statuses.get("shortlisted", 0),
            "applied_count": statuses.get("applied", 0),
            "pipeline_potential_eur": round(total_pipeline_val, 2),
            "alerts_dispatched": len(alerts),
            "avg_daily_rate_eur": avg_rate,
        }
