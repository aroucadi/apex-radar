"""End-to-End Radar Sync Pipeline Orchestrator."""

import logging
from datetime import datetime, timezone

from src.alerts.telegram import TelegramDispatcher
from src.connectors.base import BaseConnector
from src.connectors.switzerland_dach import SwitzerlandDACHConnector
from src.connectors.dach_adzuna import AdzunaConnector
from src.connectors.europe_uk import EuropeUKConnector
from src.connectors.gcc_mena import GCCMenaConnector
from src.connectors.global_remote import GlobalRemoteConnector
from src.connectors.universal_ats import UniversalATSConnector
from src.evaluator.gemini_evaluator import GeminiEvaluator
from src.models.evaluation import SyncRunReport
from src.models.lead import ContractLead, RawPosting
from src.pipeline.deduplicator import Deduplicator
from src.pipeline.gater import Gater
from src.pipeline.matcher import SpanBlankingMatcher
from src.pipeline.geo_normalizer import GeoNormalizer
from src.pipeline.role_classifier import RoleClassifier
from src.pipeline.normalizer import CompensationNormalizer
from src.scout.autonomous_calibrator import AutonomousCalibrator
from src.scout.passive_watcher import PassiveAuditWatcher
from src.storage.database import Database

logger = logging.getLogger(__name__)


class RadarOrchestrator:
    """Coordinates multi-source ingestion, gating, scoring, persistence, and alerting."""

    def __init__(
        self,
        db: Database | None = None,
        connectors: list[BaseConnector] | None = None,
        evaluator: GeminiEvaluator | None = None,
        dispatcher: TelegramDispatcher | None = None,
        matcher: SpanBlankingMatcher | None = None,
        geo_normalizer: GeoNormalizer | None = None,
        role_classifier: RoleClassifier | None = None,
        calibrator: AutonomousCalibrator | None = None,
        passive_watcher: PassiveAuditWatcher | None = None,
    ):
        self.db = db or Database()
        self.connectors = connectors or [
            SwitzerlandDACHConnector(),
            AdzunaConnector(),
            EuropeUKConnector(),
            GCCMenaConnector(),
            GlobalRemoteConnector(),
            UniversalATSConnector(),
        ]
        self.gater = Gater()
        self.normalizer = CompensationNormalizer()
        self.matcher = matcher or SpanBlankingMatcher()
        self.geo_normalizer = geo_normalizer or GeoNormalizer()
        self.role_classifier = role_classifier or RoleClassifier()
        self.calibrator = calibrator or AutonomousCalibrator(
            gater=self.gater,
            geo_normalizer=self.geo_normalizer,
            normalizer=self.normalizer,
        )
        self.passive_watcher = passive_watcher or PassiveAuditWatcher(
            gater=self.gater,
            geo_normalizer=self.geo_normalizer,
        )
        self.deduplicator = Deduplicator(db=self.db)
        self.evaluator = evaluator or GeminiEvaluator()
        self.dispatcher = dispatcher or TelegramDispatcher()

    def run_sync(self, dry_run: bool = False, region_filter: str | None = None) -> SyncRunReport:
        """Execute a full radar sync cycle."""
        run_id = f"run_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
        started_at = datetime.now(timezone.utc)
        logger.info(f"Starting Radar Sync Run: {run_id}")

        report = SyncRunReport(
            run_id=run_id,
            started_at=started_at,
            status="running",
        )

        all_raw_postings: list[RawPosting] = []

        # 1. Multi-Regional Ingestion
        for connector in self.connectors:
            if region_filter and region_filter != "all" and connector.platform_name != region_filter:
                continue
            try:
                postings = connector.fetch_postings()
                all_raw_postings.extend(postings)
                for p in postings:
                    self.db.save_raw_posting(p)
            except Exception as e:
                err_msg = f"Connector {connector.platform_name} error: {e}"
                logger.error(err_msg)
                report.errors.append(err_msg)

        report.raw_fetched = len(all_raw_postings)
        logger.info(f"Total raw postings ingested: {report.raw_fetched}")

        # In-Flight Passive Entity Discovery (learn newly emerging agencies & unknown geo hubs)
        if all_raw_postings:
            try:
                watcher_res = self.passive_watcher.audit_postings(all_raw_postings)
                if watcher_res.get("new_agencies_discovered") or watcher_res.get("new_cities_discovered"):
                    logger.info(f"RadarOrchestrator: Passive audit learned new entities: {watcher_res}")
            except Exception as e:
                logger.warning(f"RadarOrchestrator: Passive audit watcher notice: {e}")

        seen_posting_ids = set()

        # 2. Pipeline processing: Gating, Normalization, Deduplication, Scoring, Alerting
        for raw in all_raw_postings:
            # Gating (Contract & Remote)
            gate_res = self.gater.evaluate(raw)
            if not gate_res.passed:
                continue

            report.gated_passed += 1

            # Deduplication
            posting_id = self.deduplicator.generate_posting_id(
                raw.title, raw.company, raw.full_text
            )
            if posting_id in seen_posting_ids:
                report.deduplicated += 1
                continue
            seen_posting_ids.add(posting_id)

            # Staleness check
            is_stale, age_days = self.deduplicator.is_stale(raw.published_at)
            status = "stale" if is_stale else "active"

            # Compensation normalization
            compensation = self.normalizer.extract_and_normalize(raw.full_text)

            # Geographic location normalization
            geo_res = self.geo_normalizer.normalize(raw.location_raw)

            # Region mapping with dedicated Switzerland and Strategic Geographies
            region = geo_res.region if geo_res.region != "global" else "global"
            source_lower = raw.source_platform.lower()
            loc_lower = raw.location_raw.lower()
            full_blob_lower = f"{raw.title} {raw.location_raw} {raw.full_text}".lower()

            if (
                any(k in source_lower for k in ["swiss", "switzerland", "adzuna_ch"])
                or any(k in loc_lower for k in [
                    "switzerland", "suisse", "schweiz", "zurich", "zürich", "geneva", "genève",
                    "lausanne", "basel", "bern", "zug", "nyon"
                ])
                or "chf" in full_blob_lower
            ):
                region = "switzerland"
            elif (
                raw.source_platform in [
                    "free_work", "free_work_freelance", "freelancermap", "freelancermap_remote",
                    "jobserve", "wwr_management_remote", "jobicy_uk", "jobicy_europe", "adzuna_de", "adzuna_at"
                ]
                or any(geo in loc_lower for geo in [
                    "europe", "uk", "united kingdom", "london", "england", "france", "paris",
                    "germany", "berlin", "emea", "ireland", "netherlands", "spain", "italy", "austria", "vienna"
                ])
                or any(uk_k in full_blob_lower for uk_k in ["outside ir35", "inside ir35", "gbp", "£"])
            ):
                region = "europe_uk"
            elif (
                raw.source_platform in [
                    "bayt", "bayt_remote_it", "gulftalent", "gulftalent_tech",
                    "wwr_product_emea", "wwr_devops_emea", "jobicy_uae"
                ]
                or any(geo in loc_lower for geo in [
                    "dubai", "uae", "abu dhabi", "saudi", "riyadh", "qatar", "doha", "mena", "middle east", "gcc"
                ])
                or any(gcc_k in full_blob_lower for gcc_k in ["aed", "sar", "qar"])
            ):
                region = "gcc_mena"

            # Extract skills using SpanBlankingMatcher
            extracted_skills = self.matcher.extract(f"{raw.title} {raw.full_text}")

            # Compute Stage 5 Negotiation Leverage & Decision Maker Intelligence
            from src.evaluator.leverage_scorer import NegotiationLeverageScorer
            from src.evaluator.decision_maker import DecisionMakerIntelligence

            leverage = NegotiationLeverageScorer.evaluate(
                {
                    "title": raw.title,
                    "company": raw.company,
                    "age_days": age_days,
                    "is_agency": gate_res.is_agency,
                    "agency_name": gate_res.agency_name,
                    "skills_detected": extracted_skills,
                    "daily_rate_eur": compensation.daily_rate_eur,
                    "full_description": raw.full_text,
                }
            )
            decision_maker = DecisionMakerIntelligence.identify_buyer(
                {
                    "title": raw.title,
                    "company": raw.company,
                    "is_agency": gate_res.is_agency,
                    "agency_name": gate_res.agency_name,
                    "industry_domain": gate_res.industry_domain,
                    "full_description": raw.full_text,
                }
            )

            # Create lead
            lead = ContractLead(
                posting_id=posting_id,
                source_platform=raw.source_platform,
                external_id=raw.external_id,
                title=raw.title,
                company=raw.company,
                region=region,
                location_city=geo_res.city,
                location_country=geo_res.country,
                location_raw=raw.location_raw,
                workplace_type=gate_res.workplace_type,
                is_remote=gate_res.is_remote,
                remote_scope=gate_res.remote_scope,
                is_contract=gate_res.is_contract,
                contract_type=gate_res.contract_type,
                industry_domain=gate_res.industry_domain,
                compensation=compensation,
                published_date=raw.published_at,
                age_days=age_days,
                url=raw.raw_url,
                full_description=raw.full_text,
                skills_detected=extracted_skills,
                is_agency=gate_res.is_agency,
                agency_name=gate_res.agency_name,
                leverage=leverage.model_dump(),
                decision_maker=decision_maker.model_dump(),
                status=status,
            )

            # Save lead
            self.db.save_lead(lead)

            # Semantic evaluation
            evaluation = self.evaluator.evaluate(lead)
            if not evaluation.leverage:
                evaluation.leverage = leverage
            if not evaluation.decision_maker:
                evaluation.decision_maker = decision_maker
            self.db.save_evaluation(evaluation)

            if evaluation.tier == "Tier-A":
                report.tier_a_count += 1
                # Alert Dispatch for Tier-A leads
                if not self.db.is_alerted(lead.posting_id):
                    alert_event = self.dispatcher.dispatch(lead, evaluation, dry_run=dry_run)
                    self.db.record_alert(alert_event)
                    if alert_event.status == "sent":
                        report.alerts_sent += 1
            elif evaluation.tier == "Tier-B":
                report.tier_b_count += 1

        report.completed_at = datetime.now(timezone.utc)
        report.status = "partial" if report.errors else "success"
        self.db.record_sync_run(report)

        logger.info(
            f"Sync {run_id} completed: Raw={report.raw_fetched}, Gated={report.gated_passed}, "
            f"Tier-A={report.tier_a_count}, AlertsSent={report.alerts_sent}"
        )
        return report
