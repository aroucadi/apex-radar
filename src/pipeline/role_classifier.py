"""Granular Role Specialization & Priority Classifier.

Classifies contract and advisory opportunities into high-precision technical specializations
(e.g., genai_llm, data_architect, data_engineer, mlops, sox_internal_audit, cloud_security, delivery_lead).

Adapted from DACH-data-job-market role family classification and upgraded for multi-tenant executive contracts.
Supports autonomous runtime pattern learning and dynamic persistence.
"""

import json
import logging
import re
from pathlib import Path
from typing import Any, NamedTuple

from src.config import DATA_DIR

logger = logging.getLogger(__name__)


class RoleClassification(NamedTuple):
    role_specialization: str
    role_family: str
    confidence_score: float
    matched_keywords: list[str]


class RoleClassifier:
    """Classifies job titles and descriptions into granular executive specializations."""

    DEFAULT_RULES_PATH = DATA_DIR / "role_rules.json"

    BASE_DEFINITIONS: list[dict[str, Any]] = [
        {
            "id": "genai_llm",
            "family": "AI & GenAI",
            "rx": r"\b(genai|generative\s*ai|llm|llms|large\s*language\s*model|rag|retrieval\s*augmented|mcp|model\s*context\s*protocol|agentic|ai\s*agent|prompt\s*engineer|fine[\s\-]tuning)\b",
            "weight": 1.2,
        },
        {
            "id": "mlops_engineer",
            "family": "AI & Machine Learning",
            "rx": r"\b(mlops|machine\s*learning\s*operations|model\s*serving|feature\s*store|mlflow|kubeflow|wandb|model\s*deployment)\b",
            "weight": 1.1,
        },
        {
            "id": "data_architect",
            "family": "Data & Architecture",
            "rx": r"\b(data\s*architect|enterprise\s*data\s*architect|lakehouse\s*architect|warehouse\s*architect|solution\s*architect\s*data)\b",
            "weight": 1.1,
        },
        {
            "id": "data_engineer",
            "family": "Data & Architecture",
            "rx": r"\b(data\s*engineer|data\s*engineering|etl|elt|big\s*data|pyspark|spark\s*engineer|dbt|airflow)\b",
            "weight": 1.0,
        },
        {
            "id": "data_scientist",
            "family": "Data & Analytics",
            "rx": r"\b(data\s*scientist|data\s*science|machine\s*learning\s*engineer|nlp\s*engineer|computer\s*vision)\b",
            "weight": 1.0,
        },
        {
            "id": "bi_analytics",
            "family": "Data & Analytics",
            "rx": r"\b(bi\s*developer|business\s*intelligence|analytics\s*engineer|power\s*bi|tableau\s*lead|looker)\b",
            "weight": 1.0,
        },
        {
            "id": "sox_internal_audit",
            "family": "Audit, Risk & Compliance",
            "rx": r"\b(internal\s*audit|audit\s*director|sox|sox\s*404|itgc|it\s*general\s*controls|financial\s*audit|risk\s*and\s*compliance|ifrs)\b",
            "weight": 1.2,
        },
        {
            "id": "cybersecurity_ciso",
            "family": "Security & Governance",
            "rx": r"\b(ciso|chief\s*information\s*security|virtual\s*ciso|cloud\s*security|zero[\s\-]trust|secops|soc2|iso\s*27001|security\s*architect)\b",
            "weight": 1.1,
        },
        {
            "id": "delivery_lead",
            "family": "Agile & Delivery Leadership",
            "rx": r"\b(delivery\s*lead|technical\s*delivery\s*lead|agile\s*coach|scrum\s*master|program\s*director|head\s*of\s*delivery|release\s*train\s*engineer|rte)\b",
            "weight": 1.1,
        },
        {
            "id": "cloud_devops",
            "family": "Cloud & Infrastructure",
            "rx": r"\b(cloud\s*architect|cloud\s*engineer|devops\s*lead|kubernetes|terraform|platform\s*engineer|aws\s*architect|azure\s*architect)\b",
            "weight": 1.0,
        },
        {
            "id": "software_systems",
            "family": "Engineering & Systems",
            "rx": r"\b(software\s*engineer|backend\s*engineer|lead\s*developer|systems\s*architect|embedded\s*engineer|firmware)\b",
            "weight": 0.9,
        },
    ]

    def __init__(self, rules_path: Path | str | None = None):
        self.rules_path = Path(rules_path or self.DEFAULT_RULES_PATH)
        self.roles = list(self.BASE_DEFINITIONS)
        self._load_dynamic_rules()
        self._compile_regexes()

    def _compile_regexes(self) -> None:
        self._compiled: list[tuple[dict[str, Any], re.Pattern]] = [
            (role, re.compile(role["rx"], re.I)) for role in self.roles
        ]

    def _load_dynamic_rules(self) -> None:
        if self.rules_path.exists():
            try:
                with open(self.rules_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for item in data.get("roles", []):
                        if not any(r["id"] == item["id"] for r in self.roles):
                            self.roles.append(item)
            except Exception as e:
                logger.warning(f"Could not load role rules from {self.rules_path}: {e}")

    def save_rules(self) -> None:
        try:
            self.rules_path.parent.mkdir(parents=True, exist_ok=True)
            custom_roles = [r for r in self.roles if r not in self.BASE_DEFINITIONS]
            with open(self.rules_path, "w", encoding="utf-8") as f:
                json.dump({"roles": custom_roles}, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to persist role rules: {e}")

    def register_role_pattern(self, role_id: str, family: str, pattern: str, weight: float = 1.0) -> None:
        """Autonomously learn a new role specialization pattern."""
        new_def = {
            "id": role_id.lower().strip(),
            "family": family.strip(),
            "rx": pattern,
            "weight": weight,
        }
        self.roles.append(new_def)
        self._compile_regexes()
        self.save_rules()
        logger.info(f"RoleClassifier: Learned role pattern for '{role_id}' ({family})")

    def classify(self, title: str, full_text: str = "") -> RoleClassification:
        """Classify title and description into highest-priority role specialization."""
        title_low = title.lower()
        full_blob = f"{title} {full_text}".lower()

        best_role = "general_consultant"
        best_family = "General"
        best_score = 0.0
        best_matches: list[str] = []

        for role_meta, rx in self._compiled:
            title_hits = rx.findall(title_low)
            body_hits = rx.findall(full_blob)

            if not title_hits and not body_hits:
                continue

            # Title matches carry 3x weight over body mentions
            score = (len(title_hits) * 3.0 + len(body_hits) * 1.0) * role_meta.get("weight", 1.0)

            if score > best_score:
                best_score = score
                best_role = role_meta["id"]
                best_family = role_meta["family"]
                best_matches = list(set(title_hits + body_hits))[:4]

        confidence = min(1.0, round(best_score / 10.0, 2)) if best_score > 0 else 0.2

        return RoleClassification(
            role_specialization=best_role,
            role_family=best_family,
            confidence_score=confidence,
            matched_keywords=best_matches,
        )


_default_role_classifier = RoleClassifier()


def classify_role(title: str, full_text: str = "") -> RoleClassification:
    """Convenience module function for role classification."""
    return _default_role_classifier.classify(title, full_text)
