"""Strict Contract & Remote Gating Module."""

import re
from typing import NamedTuple
from src.models.lead import RawPosting


class GatingResult(NamedTuple):
    passed: bool
    is_contract: bool
    is_remote: bool
    contract_type: str
    remote_scope: str
    rejection_reasons: list[str]


class Gater:
    """Evaluates raw postings against strict contract and remote criteria."""

    # Positive contract / freelance keywords (EN, FR, DE, Swiss)
    CONTRACT_POSITIVE_RX = re.compile(
        r"\b(contract|freelance|freelancer|contractor|b2b|interim|fractional|"
        r"mandat|mandate|prestation|tjm|tagessatz|daily\s*rate|day\s*rate|outside\s*ir35|"
        r"ind[eé]pendant|prestataire|portage\s*salarial|consultant\s*ind[eé]pendant|"
        r"consultant\s*externe|c2c|corp-to-corp)\b",
        re.I,
    )

    # Positive remote keywords
    REMOTE_POSITIVE_RX = re.compile(
        r"\b(remote|100%\s*remote|fully\s*remote|full\s*remote|t[eé]l[eé]travail(?:\s*total)?|"
        r"home[\s\-]office|work\s*from\s*(?:anywhere|home)|anywhere|worldwide|distributed|virtual)\b",
        re.I,
    )

    # Negative on-site triggers
    STRICT_ONSITE_RX = re.compile(
        r"\b(no\s*remote|sur\s*site\s*uniquement|100%\s*on[\s\-]site|relocation\s*required|"
        r"hybrid\s*(?:\([3-5]\s*days|[3-5]\s*days\s*on[\s\-]site))\b",
        re.I,
    )

    # Seniority exclusions (junior/entry/student)
    JUNIOR_EXCLUSIONS_RX = re.compile(
        r"\b(intern|internship|stage|stagiaire|alternance|alternant|working\s*student|"
        r"werkstudent|entry[\s\-]level|junior|graduate\s*program)\b",
        re.I,
    )

    def evaluate(self, posting: RawPosting) -> GatingResult:
        full_blob = f"{posting.title} {posting.location_raw} {posting.full_text}".lower()
        reasons = []

        # 1. Seniority Check (Reject junior/intern roles)
        if self.JUNIOR_EXCLUSIONS_RX.search(posting.title.lower()):
            reasons.append("junior_or_internship_title")

        # 2. Contract Evaluation
        is_freelance_platform = any(
            p in posting.source_platform.lower()
            for p in ["free_work", "freelancermap", "jobserve", "swissdevjobs", "remoteok"]
        )
        has_contract_kw = bool(self.CONTRACT_POSITIVE_RX.search(full_blob))
        is_contract = is_freelance_platform or has_contract_kw

        if not is_contract:
            reasons.append("not_contract_or_freelance")

        contract_type = "contract"
        if "fractional" in full_blob:
            contract_type = "fractional"
        elif "interim" in full_blob:
            contract_type = "interim"
        elif "freelance" in full_blob or "freelancer" in full_blob:
            contract_type = "freelance"
        elif "b2b" in full_blob:
            contract_type = "b2b"
        elif "mandat" in full_blob or "mandate" in full_blob:
            contract_type = "contract"
        elif "contract" in full_blob:
            contract_type = "contract"

        # 3. Remote Evaluation
        has_strict_onsite = bool(self.STRICT_ONSITE_RX.search(full_blob))
        has_remote_kw = bool(self.REMOTE_POSITIVE_RX.search(full_blob))
        is_remote = has_remote_kw and not has_strict_onsite

        if has_strict_onsite:
            reasons.append("strict_onsite_or_heavy_hybrid")
        elif not has_remote_kw:
            reasons.append("no_remote_indicator")

        remote_scope = "emea"
        if re.search(r"\b(worldwide|anywhere|global)\b", full_blob):
            remote_scope = "worldwide"
        elif re.search(r"\b(switzerland|swiss|suisse|schweiz)\b", full_blob):
            remote_scope = "europe"
        elif re.search(r"\b(europe|eu|uk)\b", full_blob):
            remote_scope = "europe"

        passed = len(reasons) == 0

        return GatingResult(
            passed=passed,
            is_contract=is_contract,
            is_remote=is_remote,
            contract_type=contract_type,
            remote_scope=remote_scope,
            rejection_reasons=reasons,
        )
