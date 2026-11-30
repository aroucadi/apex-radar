"""Closed-Loop Feedback Controller & Active Reinforcement Engine.

Connects candidate workflow actions (Shortlisted, Dispatched, Interviewing, Won,
Ghosted, Bad Fit, Rate Low) back into the scoring, calibration, and gating layers.
Ensures the radar continuously tunes rate expectations, penalizes ghost employers,
and elevates high-converting skill combinations without manual intervention.
"""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import DATA_DIR
from src.models.user_profile import UserProfile
from src.pipeline.gater import Gater
from src.storage.database import Database

logger = logging.getLogger(__name__)


class ClosedLoopFeedbackController:
    """Processes user outcomes and dynamically calibrates the radar pipeline."""

    DEFAULT_REGISTRY_PATH = DATA_DIR / "user_feedback_registry.json"

    def __init__(
        self,
        db: Database | None = None,
        gater: Gater | None = None,
        registry_path: Path | str | None = None,
    ):
        self.db = db or Database()
        self.gater = gater or Gater()
        self.registry_path = Path(registry_path or self.DEFAULT_REGISTRY_PATH)
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_registry()

    def _ensure_registry(self) -> None:
        """Initialize JSON feedback registry if missing."""
        if not self.registry_path.exists():
            initial_data = {
                "won_contracts": [],
                "ghost_companies": {},
                "rate_rejections": [],
                "excluded_keywords": {},
                "last_updated": datetime.now(timezone.utc).isoformat(),
            }
            try:
                self.registry_path.write_text(json.dumps(initial_data, indent=2), encoding="utf-8")
            except Exception as e:
                logger.warning(f"Could not initialize feedback registry: {e}")

    def _load_registry(self) -> dict[str, Any]:
        """Load persistent feedback state."""
        try:
            return json.loads(self.registry_path.read_text(encoding="utf-8"))
        except Exception:
            return {"won_contracts": [], "ghost_companies": {}, "rate_rejections": [], "excluded_keywords": {}}

    def _save_registry(self, data: dict[str, Any]) -> None:
        """Save persistent feedback state."""
        data["last_updated"] = datetime.now(timezone.utc).isoformat()
        try:
            self.registry_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except Exception as e:
            logger.warning(f"Could not persist feedback registry: {e}")

    def process_deal_event(
        self,
        user_id: str,
        posting_id: str,
        stage: str,
        notes: str = "",
        actual_rate_eur: float | None = None,
        feedback_reason: str | None = None,
    ) -> dict[str, Any]:
        """Process a deal stage transition or feedback event and update system telemetry."""
        # 1. Persist to database interaction log
        self.db.update_user_lead_status(
            user_id=user_id,
            posting_id=posting_id,
            status=stage,
            notes=notes,
            actual_rate_eur=actual_rate_eur,
            feedback_reason=feedback_reason,
        )

        reg = self._load_registry()
        actions_taken = []

        # 2. Extract lead details
        lead_dict = self.db.get_lead(posting_id) or {}
        company = lead_dict.get("company", "Unknown")
        is_agency = bool(lead_dict.get("is_agency", False))
        agency_name = lead_dict.get("agency_name")
        lead_rate = float(lead_dict.get("daily_rate_eur") or 0.0)

        # 3. Handle specific stage triggers
        if stage == "won":
            won_record = {
                "user_id": user_id,
                "posting_id": posting_id,
                "company": company,
                "rate_eur": actual_rate_eur or lead_rate,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }
            reg["won_contracts"].append(won_record)
            actions_taken.append(f"Recorded won contract at {company} (€{won_record['rate_eur']:.0f}/d)")

            # Auto-update profile target rate floor if actual won rate exceeds current target
            profile = self.db.get_user_profile(user_id)
            if profile and actual_rate_eur and actual_rate_eur > profile.target_day_rate_eur:
                profile.target_day_rate_eur = actual_rate_eur
                self.db.save_user_profile(profile)
                actions_taken.append(f"Elevated candidate {user_id} target rate to €{actual_rate_eur:.0f}/d")

        elif stage == "ghosted":
            target_entity = agency_name if (is_agency and agency_name) else company
            curr_count = reg["ghost_companies"].get(target_entity, 0) + 1
            reg["ghost_companies"][target_entity] = curr_count
            actions_taken.append(f"Incremented ghost strike count for {target_entity} (Total: {curr_count})")

            # If ghost threshold reached (>= 3 strikes), penalize or register into gater
            if curr_count >= 3:
                pattern = f"\\b{target_entity.lower()}\\b"
                self.gater.register_invalid_pattern(pattern)
                actions_taken.append(f"Entity {target_entity} flagged as persistent ghost; registered in gater exclusion rules.")

        elif stage == "rejected_rate_low":
            threshold = actual_rate_eur or lead_rate
            if threshold > 0:
                reg["rate_rejections"].append({"user_id": user_id, "rate_eur": threshold})
                actions_taken.append(f"Recorded rate rejection below €{threshold:.0f}/d for {user_id}")

        elif stage == "rejected_bad_fit" and feedback_reason:
            user_excludes = reg["excluded_keywords"].setdefault(user_id, [])
            tokens = [w.strip().lower() for w in feedback_reason.split(",") if len(w.strip()) >= 3]
            for t in tokens:
                if t not in user_excludes:
                    user_excludes.append(t)
                    actions_taken.append(f"Registered user-specific negative keyword '{t}' for {user_id}")

        self._save_registry(reg)

        return {
            "status": "success",
            "user_id": user_id,
            "posting_id": posting_id,
            "stage": stage,
            "actions_taken": actions_taken,
        }

    def get_user_exclusion_keywords(self, user_id: str) -> list[str]:
        """Retrieve negative keywords learned for this candidate."""
        reg = self._load_registry()
        return reg.get("excluded_keywords", {}).get(user_id, [])

    def get_ghost_entities(self) -> dict[str, int]:
        """Retrieve catalog of companies or agencies flagged for ghosting."""
        reg = self._load_registry()
        return reg.get("ghost_companies", {})
