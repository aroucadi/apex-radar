"""Google Cloud Firestore persistence adapter for Apex Radar."""

import logging
from datetime import datetime, timezone
from typing import Any

from google.cloud import firestore
from src.config import settings
from src.models.evaluation import MatchEvaluation, SyncRunReport, TelegramAlert
from src.models.lead import Compensation, ContractLead, RawPosting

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
        self.col_users = self.client.collection("apex_radar_users")
        self.col_user_interactions = self.client.collection("apex_radar_user_interactions")
        self.col_telemetry = self.client.collection("apex_radar_telemetry")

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
            "is_agency": bool(getattr(lead, "is_agency", False)),
            "agency_name": getattr(lead, "agency_name", None),
            "leverage_data": lead.leverage if getattr(lead, "leverage", None) else None,
            "decision_maker_data": lead.decision_maker if getattr(lead, "decision_maker", None) else None,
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

    # ---------------- Multi-Tenant User Workspaces ----------------
    def save_user_profile(self, profile: Any) -> None:
        """Insert or update candidate profile in Firestore."""
        from src.models.user_profile import UserProfile
        if not isinstance(profile, UserProfile):
            profile = UserProfile(**profile)

        personas_data = {k: p.model_dump() for k, p in profile.target_personas.items()}
        self.col_users.document(profile.user_id).set({
            "user_id": profile.user_id,
            "name": profile.name,
            "headline": profile.headline,
            "location": profile.location,
            "years_experience": profile.years_experience,
            "target_industry": profile.target_industry,
            "preferred_workplace": profile.preferred_workplace,
            "preferred_contract_types": profile.preferred_contract_types,
            "target_day_rate_eur": profile.target_day_rate_eur,
            "target_annual_salary_eur": profile.target_annual_salary_eur,
            "target_contract_types": profile.target_contract_types,
            "preferred_regions": profile.preferred_regions,
            "core_competencies": profile.core_competencies,
            "flagship_achievements": profile.flagship_achievements,
            "previous_clients_employers": profile.previous_clients_employers,
            "target_personas": personas_data,
            "raw_cv_text": profile.raw_cv_text,
            "is_demo": profile.is_demo,
            "updated_at": firestore.SERVER_TIMESTAMP,
        })

    def get_user_profile(self, user_id: str) -> Any | None:
        """Fetch candidate profile from Firestore, with fallback to demo profiles."""
        from src.models.user_profile import UserProfile, TargetPersona
        from src.evaluator.cv_parser import CVParser

        doc = self.col_users.document(user_id).get()
        if doc.exists:
            d = doc.to_dict() or {}
            personas_raw = d.get("target_personas") or {}
            personas = {k: TargetPersona(**p) for k, p in personas_raw.items()}
            return UserProfile(
                user_id=d.get("user_id", user_id),
                name=d.get("name", "Candidate"),
                headline=d.get("headline", ""),
                location=d.get("location", "Europe / Remote"),
                years_experience=d.get("years_experience", "10+"),
                target_industry=d.get("target_industry", "General"),
                preferred_workplace=d.get("preferred_workplace", ["remote", "hybrid", "onsite"]),
                preferred_contract_types=d.get("preferred_contract_types", ["contract", "permanent", "interim"]),
                target_day_rate_eur=float(d.get("target_day_rate_eur", 700.0)),
                target_annual_salary_eur=float(d.get("target_annual_salary_eur", 120000.0)),
                target_contract_types=d.get("target_contract_types", []),
                preferred_regions=d.get("preferred_regions", []),
                core_competencies=d.get("core_competencies", []),
                flagship_achievements=d.get("flagship_achievements", []),
                previous_clients_employers=d.get("previous_clients_employers", []),
                target_personas=personas,
                raw_cv_text=d.get("raw_cv_text", ""),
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
        for doc in self.col_users.stream():
            p = self.get_user_profile(doc.id)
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
        """Update workflow status and feedback of a lead specifically for this user in Firestore."""
        doc_id = f"{user_id}_{posting_id}"
        payload = {
            "user_id": user_id,
            "posting_id": posting_id,
            "status": status,
            "updated_at": firestore.SERVER_TIMESTAMP,
        }
        if notes:
            payload["notes"] = notes
        if actual_rate_eur is not None:
            payload["actual_rate_eur"] = actual_rate_eur
        if feedback_reason:
            payload["feedback_reason"] = feedback_reason

        self.col_user_interactions.document(doc_id).set(payload, merge=True)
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
        for doc in self.col_user_interactions.where("user_id", "==", user_id).stream():
            ud = doc.to_dict() or {}
            user_statuses[ud.get("posting_id")] = ud.get("status", "active")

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
        pipeline_val = sum((l.get("daily_rate_eur") or target_rate) * 110.0 for l in leads if l.get("tier") in ["Tier-A", "Tier-B"])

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
            "pipeline_potential_eur": round(pipeline_val, 0),
            "target_day_rate_eur": target_rate,
        }

    # ---------------- Telemetry Events ----------------
    def record_telemetry_event(
        self,
        event_name: str,
        user_id: str | None = None,
        properties: dict[str, Any] | None = None,
    ) -> int:
        doc_ref = self.col_telemetry.document()
        doc_ref.set({
            "event_name": event_name,
            "user_id": user_id,
            "properties": properties or {},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        return 1

    def get_telemetry_events(
        self,
        event_name: str | None = None,
        user_id: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        query = self.col_telemetry
        if event_name:
            query = query.where("event_name", "==", event_name)
        if user_id:
            query = query.where("user_id", "==", user_id)
        docs = query.limit(limit).stream()
        return [{"id": d.id, **d.to_dict()} for d in docs]

    def get_cohort_telemetry(self, event_name: str, since_days: int = 7) -> list[dict[str, Any]]:
        """Retrieve cohort telemetry events occurring within the specified window."""
        from datetime import timedelta
        cutoff = (datetime.now(timezone.utc) - timedelta(days=since_days)).isoformat()
        docs = (
            self.col_telemetry
            .where("event_name", "==", event_name)
            .where("timestamp", ">=", cutoff)
            .stream()
        )
        return [{"id": d.id, **d.to_dict()} for d in docs]
