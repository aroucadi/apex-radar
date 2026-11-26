"""Dynamic Gating & Classification Module for Multi-Tenant Opportunities."""

import re
from typing import NamedTuple, Literal
from src.models.lead import RawPosting


class GatingResult(NamedTuple):
    passed: bool
    is_contract: bool
    is_remote: bool
    contract_type: str
    workplace_type: Literal["remote", "hybrid", "onsite"]
    remote_scope: str
    industry_domain: str
    rejection_reasons: list[str]


class Gater:
    """Evaluates and classifies raw postings across workplace types, contracts, and industries."""

    # Contract keywords
    CONTRACT_POSITIVE_RX = re.compile(
        r"\b(contract|freelance|freelancer|contractor|b2b|interim|fractional|"
        r"mandat|mandate|prestation|tjm|tagessatz|daily\s*rate|day\s*rate|outside\s*ir35|"
        r"ind[eé]pendant|prestataire|portage\s*salarial|consultant\s*ind[eé]pendant|"
        r"consultant\s*externe|c2c|corp-to-corp)\b",
        re.I,
    )

    PERMANENT_RX = re.compile(
        r"\b(permanent|full[\s\-]time|cdi|festanstellung|direct[\s\-]hire|unbefristet|staff\s*role)\b",
        re.I,
    )

    # Remote & Workplace keywords
    REMOTE_POSITIVE_RX = re.compile(
        r"\b(remote|100%\s*remote|fully\s*remote|full\s*remote|t[eé]l[eé]travail(?:\s*total)?|"
        r"home[\s\-]office|work\s*from\s*(?:anywhere|home)|anywhere|worldwide|distributed|virtual)\b",
        re.I,
    )

    HYBRID_RX = re.compile(
        r"\b(hybrid|hybride|partially\s*remote|flex\s*work|occasional\s*travel|remote[\s\/]onsite)\b",
        re.I,
    )

    STRICT_ONSITE_RX = re.compile(
        r"\b(no\s*remote|sur\s*site\s*uniquement|100%\s*on[\s\-]site|relocation\s*required|"
        r"office[\s\-]based|presence\s*sur\s*site)\b",
        re.I,
    )

    # Seniority exclusions (junior/entry/student)
    JUNIOR_EXCLUSIONS_RX = re.compile(
        r"\b(intern|internship|stage|stagiaire|alternance|alternant|working\s*student|"
        r"werkstudent|entry[\s\-]level|junior|graduate\s*program)\b",
        re.I,
    )

    # Industry classifications
    AUDIT_FINANCE_RX = re.compile(r"\b(audit|internal\s*audit|sox|risk|compliance|ifrs|accounting|finance|comptabilit[eé]|controller|financial|cfo|treasury)\b", re.I)
    AI_DATA_RX = re.compile(r"\b(ai|genai|llm|machine\s*learning|data\s*science|data\s*engineer|deep\s*learning|mcp|agentic|computer\s*vision|nlp)\b", re.I)
    ENGINEERING_RX = re.compile(r"\b(software|developer|engineer|cloud|devops|architect|sysadmin|frontend|backend|fullstack|kubernetes|aws|java|python)\b", re.I)
    OPERATIONS_MGMT_RX = re.compile(r"\b(delivery|agile|scrum|product\s*manager|project\s*manager|program\s*manager|operations|vp|director|head\s*of)\b", re.I)
    HEALTHCARE_RX = re.compile(r"\b(healthcare|medical|clinical|pharma|biotech|sant[eé]|hospital)\b", re.I)
    LEGAL_RX = re.compile(r"\b(legal|counsel|attorney|juriste|regulatory|gdpr|dpo)\b", re.I)

    def __init__(self, strict_remote: bool = False, strict_contract: bool = False):
        self.strict_remote = strict_remote
        self.strict_contract = strict_contract

    def evaluate(self, posting: RawPosting) -> GatingResult:
        full_blob = f"{posting.title} {posting.location_raw} {posting.full_text}".lower()
        reasons = []

        # 1. Seniority Check (Filter entry/intern roles)
        if self.JUNIOR_EXCLUSIONS_RX.search(posting.title.lower()):
            reasons.append("junior_or_internship_title")

        # 2. Contract vs Permanent Classification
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

        # 3. Workplace Classification (Remote vs Hybrid vs Onsite)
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

        # 4. Industry Domain Classification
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
        )
