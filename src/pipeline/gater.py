"""Dynamic Gating, Classification & Intermediary Detection Module.

Hardened with zero-hardcoded, autonomously self-evolving filters:
- Multi-lingual Junior & Student Program Exclusions (German Ausbildung/Duales Studium/Praktikum/Werkstudent + EN/FR)
- Speculative & Invalid Job Posting Rejection (Initiativbewerbung / Talentpool / Spontaneous)
- Recruitment Agency & Intermediary Detection (Hays, GULP, Michael Page, Randstad, SOLCOM, etc.)
- Dynamic runtime rule registration and persistent JSON caching
"""

import json
import logging
import re
from pathlib import Path
from typing import Literal, NamedTuple

from src.config import DATA_DIR
from src.models.lead import RawPosting

logger = logging.getLogger(__name__)


class GatingResult(NamedTuple):
    passed: bool
    is_contract: bool
    is_remote: bool
    contract_type: str
    workplace_type: Literal["remote", "hybrid", "onsite"]
    remote_scope: str
    industry_domain: str
    rejection_reasons: list[str]
    is_agency: bool = False
    agency_name: str | None = None


class Gater:
    """Evaluates and classifies raw postings across workplace types, contracts, seniority, and agencies."""

    DEFAULT_RULES_PATH = DATA_DIR / "gater_rules.json"

    # Base Contract keywords
    BASE_CONTRACT_KEYWORDS = [
        r"\b(contract|freelance|freelancer|contractor|b2b|interim|fractional|"
        r"mandat|mandate|prestation|tjm|tagessatz|daily\s*rate|day\s*rate|outside\s*ir35|"
        r"ind[eé]pendant|prestataire|portage\s*salarial|consultant\s*ind[eé]pendant|"
        r"consultant\s*externe|c2c|corp-to-corp)\b"
    ]

    BASE_PERMANENT_KEYWORDS = [
        r"\b(permanent|full[\s\-]time|cdi|festanstellung|direct[\s\-]hire|unbefristet|staff\s*role)\b"
    ]

    # Base Remote & Workplace keywords
    BASE_REMOTE_KEYWORDS = [
        r"\b(remote|100%\s*remote|fully\s*remote|full\s*remote|t[eé]l[eé]travail(?:\s*total)?|"
        r"home[\s\-]office|work\s*from\s*(?:anywhere|home)|anywhere|worldwide|distributed|virtual)\b"
    ]

    BASE_HYBRID_KEYWORDS = [
        r"\b(hybrid|hybride|partially\s*remote|flex\s*work|occasional\s*travel|remote[\s\/]onsite)\b"
    ]

    BASE_STRICT_ONSITE_KEYWORDS = [
        r"\b(no\s*remote|sur\s*site\s*uniquement|100%\s*on[\s\-]site|relocation\s*required|"
        r"office[\s\-]based|presence\s*sur\s*site)\b"
    ]

    # German and International Junior/Entry/Student Exclusions
    BASE_JUNIOR_EXCLUSIONS = [
        r"\bausbildung\b",
        r"\bduales?\s*studium\b",
        r"\bdualer\s*bachelor\b",
        r"\bwerkstudierend\b",
        r"\bpraktikum\b",
        r"\bpraktikant\b",
        r"\btrainee\b",
        r"\btraineeprogramm\b",
        r"\bbachelor\s*thesis\b",
        r"\bmaster\s*student\b",
        r"\bstudienkolleg\b",
        r"\bbachelor\s*of\s*science\b",
        r"\bdhbw\b",
        r"\bhwr\b",
        r"\babschlussarbeit\b",
        r"\babsolvent\b",
        r"\beinsteiger\b",
        r"\bintern\b",
        r"\binternship\b",
        r"\bstage\b",
        r"\bstagiaire\b",
        r"\balternance\b",
        r"\balternant\b",
        r"\bworking\s*student\b",
        r"\bwerkstudent\b",
        r"\bentry[\s\-]level\b",
        r"\bjunior\b",
        r"\bgraduate\s*program\b",
    ]

    # Speculative / Talent Pool / Corrupt Posting Exclusions
    BASE_INVALID_PATTERNS = [
        r"^initiativbewerbung\b",
        r"\binitiativbewerbung\b",
        r"\btalentpool\b",
        r"\btalent[\s\-]pool\b",
        r"\btalent[\s\-]network\b",
        r"^deine\s*aufgaben\b",
        r"^\"+title",
        r"^zum\s*\d",
        r"^wachstum\s*durch\b",
        r"\bcandidature\s*spontan[eé]e\b",
        r"\bspontaneous\s*application\b",
        r"\bspeculative\s*application\b",
    ]

    # Staffing Agencies & Intermediaries
    BASE_AGENCY_PATTERNS: list[tuple[str, str]] = [
        (r"\bhays\b", "Hays"),
        (r"\b(michael\s*page|page\s*personnel|page\s*group)\b", "Michael Page"),
        (r"\brandstad\b", "Randstad"),
        (r"\brobert\s*half\b", "Robert Half"),
        (r"\bexperis\b", "Experis"),
        (r"\bgulp\b", "GULP"),
        (r"\bsolcom\b", "SOLCOM"),
        (r"\badecco\b", "Adecco"),
        (r"\bbrunel\b", "Brunel"),
        (r"\bcomputer\s*futures\b", "Computer Futures"),
        (r"\bteksystems\b", "TEKsystems"),
        (r"\bmodis\b", "Modis"),
        (r"\bamoria\s*bond\b", "Amoria Bond"),
        (r"\bdarwin\s*recruitment\b", "Darwin Recruitment"),
        (r"\baustin\s*fraser\b", "Austin Fraser"),
        (r"\bnigel\s*frank\b", "Nigel Frank"),
        (r"\bharvey\s*nash\b", "Harvey Nash"),
        (r"\bk[\s\-]force\b", "Kforce"),
        (r"\bhuzzle\b", "Huzzle"),
        (r"\b(recruitment\s*agency|staffing\s*agency|recruiting\s*agency|personaldienstleister|cabinet\s*de\s*recrutement)\b", "Recruitment Intermediary"),
    ]

    # Industry classifications
    AUDIT_FINANCE_RX = re.compile(
        r"\b(audit|internal\s*audit|sox|risk|compliance|ifrs|accounting|finance|comptabilit[eé]|controller|financial|cfo|treasury)\b",
        re.I,
    )
    AI_DATA_RX = re.compile(
        r"\b(ai|genai|llm|machine\s*learning|data\s*science|data\s*engineer|deep\s*learning|mcp|agentic|computer\s*vision|nlp)\b",
        re.I,
    )
    ENGINEERING_RX = re.compile(
        r"\b(software|developer|engineer|cloud|devops|architect|sysadmin|frontend|backend|fullstack|kubernetes|aws|java|python)\b",
        re.I,
    )
    OPERATIONS_MGMT_RX = re.compile(
        r"\b(delivery|agile|scrum|product\s*manager|project\s*manager|program\s*manager|operations|vp|director|head\s*of)\b",
        re.I,
    )
    HEALTHCARE_RX = re.compile(
        r"\b(healthcare|medical|clinical|pharma|biotech|sant[eé]|hospital)\b",
        re.I,
    )
    LEGAL_RX = re.compile(
        r"\b(legal|counsel|attorney|juriste|regulatory|gdpr|dpo)\b",
        re.I,
    )

    def __init__(
        self,
        strict_remote: bool = False,
        strict_contract: bool = False,
        rules_path: Path | str | None = None,
    ):
        self.strict_remote = strict_remote
        self.strict_contract = strict_contract
        self.rules_path = Path(rules_path or self.DEFAULT_RULES_PATH)

        # Dynamic pattern lists
        self.junior_patterns = list(self.BASE_JUNIOR_EXCLUSIONS)
        self.invalid_patterns = list(self.BASE_INVALID_PATTERNS)
        self.agency_patterns = list(self.BASE_AGENCY_PATTERNS)
        self.contract_positive_patterns = list(self.BASE_CONTRACT_KEYWORDS)
        self.remote_positive_patterns = list(self.BASE_REMOTE_KEYWORDS)

        self._load_dynamic_rules()
        self._recompile_regexes()

    def _recompile_regexes(self) -> None:
        """Compile regexes for efficient batch execution."""
        self.JUNIOR_EXCLUSIONS_RX = re.compile(
            "|".join(f"(?:{p})" for p in self.junior_patterns),
            re.I,
        )
        self.INVALID_RX = re.compile(
            "|".join(f"(?:{p})" for p in self.invalid_patterns),
            re.I,
        )
        self.CONTRACT_POSITIVE_RX = re.compile(
            "|".join(f"(?:{p})" for p in self.contract_positive_patterns),
            re.I,
        )
        self.REMOTE_POSITIVE_RX = re.compile(
            "|".join(f"(?:{p})" for p in self.remote_positive_patterns),
            re.I,
        )
        self.PERMANENT_RX = re.compile(
            "|".join(f"(?:{p})" for p in self.BASE_PERMANENT_KEYWORDS),
            re.I,
        )
        self.HYBRID_RX = re.compile(
            "|".join(f"(?:{p})" for p in self.BASE_HYBRID_KEYWORDS),
            re.I,
        )
        self.STRICT_ONSITE_RX = re.compile(
            "|".join(f"(?:{p})" for p in self.BASE_STRICT_ONSITE_KEYWORDS),
            re.I,
        )

        self._compiled_agency_patterns: list[tuple[re.Pattern, str]] = [
            (re.compile(rx_str, re.I), name) for rx_str, name in self.agency_patterns
        ]

    def _load_dynamic_rules(self) -> None:
        """Load autonomously learned rules from persistent storage."""
        if not self.rules_path.exists():
            return
        try:
            with open(self.rules_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for p in data.get("junior_exclusions", []):
                    if p not in self.junior_patterns:
                        self.junior_patterns.append(p)
                for p in data.get("invalid_patterns", []):
                    if p not in self.invalid_patterns:
                        self.invalid_patterns.append(p)
                for item in data.get("agency_patterns", []):
                    p, name = item[0], item[1]
                    if not any(existing[0] == p for existing in self.agency_patterns):
                        self.agency_patterns.append((p, name))
                for p in data.get("contract_positive_patterns", []):
                    if p not in self.contract_positive_patterns:
                        self.contract_positive_patterns.append(p)
                for p in data.get("remote_positive_patterns", []):
                    if p not in self.remote_positive_patterns:
                        self.remote_positive_patterns.append(p)
        except Exception as e:
            logger.warning(f"Could not load dynamic gater rules from {self.rules_path}: {e}")

    def save_rules(self) -> None:
        """Persist learned rules to JSON."""
        try:
            self.rules_path.parent.mkdir(parents=True, exist_ok=True)
            data = {
                "junior_exclusions": [p for p in self.junior_patterns if p not in self.BASE_JUNIOR_EXCLUSIONS],
                "invalid_patterns": [p for p in self.invalid_patterns if p not in self.BASE_INVALID_PATTERNS],
                "agency_patterns": [p for p in self.agency_patterns if p not in self.BASE_AGENCY_PATTERNS],
                "contract_positive_patterns": [p for p in self.contract_positive_patterns if p not in self.BASE_CONTRACT_KEYWORDS],
                "remote_positive_patterns": [p for p in self.remote_positive_patterns if p not in self.BASE_REMOTE_KEYWORDS],
            }
            with open(self.rules_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Failed to persist dynamic gater rules: {e}")

    def register_junior_exclusion(self, pattern: str) -> None:
        """Autonomously learn a new junior/internship exclusion pattern."""
        if pattern not in self.junior_patterns:
            self.junior_patterns.append(pattern)
            self._recompile_regexes()
            self.save_rules()
            logger.info(f"Gater: Learned junior exclusion pattern '{pattern}'")

    def register_invalid_pattern(self, pattern: str) -> None:
        """Autonomously learn a new speculative/invalid posting pattern."""
        if pattern not in self.invalid_patterns:
            self.invalid_patterns.append(pattern)
            self._recompile_regexes()
            self.save_rules()
            logger.info(f"Gater: Learned invalid posting pattern '{pattern}'")

    def register_agency_pattern(self, pattern: str, agency_name: str | None = None) -> None:
        """Autonomously learn a recruitment agency pattern."""
        name = agency_name or "Staffing Agency"
        if not any(existing[0] == pattern for existing in self.agency_patterns):
            self.agency_patterns.append((pattern, name))
            self._recompile_regexes()
            self.save_rules()
            logger.info(f"Gater: Learned agency pattern '{pattern}' -> {name}")

    def register_contract_pattern(self, pattern: str) -> None:
        """Autonomously learn a contract indicator pattern."""
        if pattern not in self.contract_positive_patterns:
            self.contract_positive_patterns.append(pattern)
            self._recompile_regexes()
            self.save_rules()
            logger.info(f"Gater: Learned contract indicator pattern '{pattern}'")

    def register_remote_pattern(self, pattern: str) -> None:
        """Autonomously learn a remote indicator pattern."""
        if pattern not in self.remote_positive_patterns:
            self.remote_positive_patterns.append(pattern)
            self._recompile_regexes()
            self.save_rules()
            logger.info(f"Gater: Learned remote indicator pattern '{pattern}'")

    def evaluate(self, posting: RawPosting) -> GatingResult:
        """Evaluate and classify raw posting across all dimensions."""
        full_blob = f"{posting.title} {posting.location_raw} {posting.full_text}".lower()
        reasons = []

        # 1. Speculative & Invalid Posting Check (e.g. Initiativbewerbung, Talentpool)
        if self.INVALID_RX.search(posting.title.strip()) or self.INVALID_RX.search(posting.full_text[:300]):
            reasons.append("speculative_or_invalid_posting")

        # 2. Seniority Check (Filter entry/intern/student roles)
        if self.JUNIOR_EXCLUSIONS_RX.search(posting.title.lower()):
            reasons.append("junior_or_internship_title")

        # 3. Agency / Intermediary Detection
        is_agency = False
        agency_name: str | None = None
        agency_search_target = f"{posting.company} {posting.source_platform} {posting.title} {posting.full_text[:400]}"
        for rx, name in self._compiled_agency_patterns:
            if rx.search(agency_search_target):
                is_agency = True
                agency_name = name
                break

        # 4. Contract vs Permanent Classification
        has_contract_kw = bool(self.CONTRACT_POSITIVE_RX.search(full_blob))
        is_freelance_platform = any(
            p in posting.source_platform.lower()
            for p in ["free_work", "freelancermap", "jobserve"]
        )
        is_contract = is_freelance_platform or has_contract_kw

        contract_type = "permanent"
        if "fractional" in full_blob:
            contract_type = "fractional"
        elif "interim" in full_blob:
            contract_type = "interim"
        elif "freelance" in full_blob or "freelancer" in full_blob:
            contract_type = "freelance"
        elif "b2b" in full_blob:
            contract_type = "b2b"
        elif "mandat" in full_blob or "mandate" in full_blob or is_contract:
            contract_type = "contract"
        elif self.PERMANENT_RX.search(full_blob):
            contract_type = "permanent"

        # 5. Workplace Classification (Remote vs Hybrid vs Onsite)
        has_strict_onsite = bool(self.STRICT_ONSITE_RX.search(full_blob))
        has_hybrid = bool(self.HYBRID_RX.search(full_blob))
        has_remote = bool(self.REMOTE_POSITIVE_RX.search(full_blob))

        if has_strict_onsite:
            workplace_type = "onsite"
            is_remote = False
        elif has_hybrid or ("hybrid" in posting.location_raw.lower()):
            workplace_type = "hybrid"
            is_remote = False
        elif has_remote or ("remote" in posting.location_raw.lower()):
            workplace_type = "remote"
            is_remote = True
        else:
            workplace_type = "onsite"
            is_remote = False

        # 6. Industry Domain Classification
        if self.AUDIT_FINANCE_RX.search(full_blob):
            industry_domain = "Finance & Audit"
        elif self.AI_DATA_RX.search(full_blob):
            industry_domain = "AI & Data"
        elif self.ENGINEERING_RX.search(full_blob):
            industry_domain = "Engineering & Cloud"
        elif self.OPERATIONS_MGMT_RX.search(full_blob):
            industry_domain = "Operations & Management"
        elif self.HEALTHCARE_RX.search(full_blob):
            industry_domain = "Healthcare"
        elif self.LEGAL_RX.search(full_blob):
            industry_domain = "Legal & Governance"
        else:
            industry_domain = "General"

        remote_scope = "emea"
        if re.search(r"\b(worldwide|anywhere|global)\b", full_blob):
            remote_scope = "worldwide"
        elif re.search(r"\b(switzerland|swiss|suisse|schweiz)\b", full_blob):
            remote_scope = "switzerland"
        elif re.search(r"\b(europe|eu|uk)\b", full_blob):
            remote_scope = "europe"

        # Strict checks if explicitly configured
        if self.strict_contract and not is_contract:
            reasons.append("not_contract_or_freelance")

        if self.strict_remote:
            if has_strict_onsite:
                reasons.append("strict_onsite_or_heavy_hybrid")
            elif not is_remote:
                reasons.append("no_remote_indicator")

        passed = len(reasons) == 0

        return GatingResult(
            passed=passed,
            is_contract=is_contract,
            is_remote=is_remote,
            contract_type=contract_type,
            workplace_type=workplace_type,
            remote_scope=remote_scope,
            industry_domain=industry_domain,
            rejection_reasons=reasons,
            is_agency=is_agency,
            agency_name=agency_name,
        )
