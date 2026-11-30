"""Economic Buyer & Decision-Maker Intelligence.

Infers the exact executive buyer persona (e.g., CISO, VP of Engineering, Chief Audit Executive)
and generates copyable LinkedIn Sales Navigator & Google X-Ray search strings so elite
contractors bypass HR/ATS filters and strike the budget holder directly.
"""

from typing import Any
from src.models.evaluation import DecisionMakerTarget
from src.models.lead import ContractLead


class DecisionMakerIntelligence:
    """Infers economic buyer persona and generates direct outreach search strings."""

    @classmethod
    def identify_buyer(cls, lead: ContractLead | dict[str, Any]) -> DecisionMakerTarget:
        """Infer target executive sponsor based on role family, industry, and intermediary status."""
        if isinstance(lead, dict):
            title = str(lead.get("title", "")).lower()
            company = str(lead.get("company", "Company")).strip()
            is_agency = bool(lead.get("is_agency", False))
            agency_name = str(lead.get("agency_name") or "Staffing Firm").strip()
            industry = str(lead.get("industry_domain", "General")).lower()
            full_text = f"{title} {lead.get('full_description', '')}".lower()
        else:
            title = str(lead.title).lower()
            company = str(lead.company).strip()
            is_agency = bool(lead.is_agency)
            agency_name = str(lead.agency_name or "Staffing Firm").strip()
            industry = str(lead.industry_domain).lower()
            full_text = f"{title} {lead.full_description}".lower()

        clean_company = company.replace('"', '').replace("'", "")
        clean_agency = agency_name.replace('"', '').replace("'", "")

        # 1. Intermediary / Recruitment Agency Handling
        if is_agency:
            titles = [
                "Managing Consultant",
                "Principal Recruitment Consultant",
                "Practice Lead",
                "Account Director",
            ]
            dept = "Executive Search & Staffing Practice"
            query = f'site:linkedin.com/in ("Managing Consultant" OR "Principal Consultant" OR "Practice Lead") "{clean_agency}"'
            rationale = (
                f"The Practice Lead or Managing Consultant at {clean_agency} holds the exclusive client submission relationship. "
                "Reaching them directly with a pre-formatted candidate briefing bypasses automated recruiter resume scanners."
            )
            return DecisionMakerTarget(
                suggested_titles=titles,
                department=dept,
                linkedin_search_query=query,
                outreach_rationale=rationale,
            )

        # 2. Direct Corporate Client — Granular Role & Domain Mapping
        if any(k in full_text for k in ["sox", "itgc", "internal audit", "compliance", "regulatory", "audit committee"]):
            titles = [
                "Chief Audit Executive",
                "VP of Internal Audit",
                "Chief Risk Officer",
                "Head of SOX & ITGC Compliance",
            ]
            dept = "Internal Audit, Risk & Regulatory Governance"
            query = f'site:linkedin.com/in ("Chief Audit Executive" OR "VP of Internal Audit" OR "Chief Risk Officer") "{clean_company}"'
            rationale = (
                "The Chief Audit Executive or VP of Internal Audit is personally accountable to the Audit Committee "
                "for control deficiencies and holds dedicated budget for independent assurance specialists."
            )
        elif any(k in full_text for k in ["ciso", "cybersecurity", "infosec", "secops", "soc", "penetration", "zero trust"]):
            titles = [
                "CISO (Chief Information Security Officer)",
                "VP of Information Security",
                "Head of SecOps & Cloud Security",
                "Director of Cyber Risk",
            ]
            dept = "Information Security & Risk"
            query = f'site:linkedin.com/in ("CISO" OR "VP of Information Security" OR "Head of Security") "{clean_company}"'
            rationale = (
                "The CISO holds autonomous discretionary budget to engage elite security advisors "
                "to mitigate breach liability and pass external regulatory audits."
            )
        elif any(k in full_text for k in ["genai", "llm", "data architect", "machine learning", "mlops", "lakehouse", "data engineer"]):
            titles = [
                "VP of Engineering",
                "Chief Data Officer",
                "Head of AI / Data Platform",
                "Director of Data & Machine Learning",
            ]
            dept = "Engineering, AI & Data Architecture"
            query = f'site:linkedin.com/in ("VP of Engineering" OR "Chief Data Officer" OR "Head of AI") "{clean_company}"'
            rationale = (
                "The VP of Engineering or Chief Data Officer owns delivery velocity, LLM latency SLAs, "
                "and architectural scaling benchmarks."
            )
        elif any(k in full_text for k in ["delivery lead", "agile", "scrum", "transformation", "program director", "fractional head"]):
            titles = [
                "Head of Delivery",
                "VP of Product Engineering",
                "Director of Engineering Operations",
                "Chief Operating Officer",
            ]
            dept = "Delivery & Operational Scaling"
            query = f'site:linkedin.com/in ("Head of Delivery" OR "VP of Product Engineering" OR "Director of Engineering Operations") "{clean_company}"'
            rationale = (
                "The Head of Delivery or VP of Product Engineering is accountable for unblocking cross-functional bottlenecks "
                "and accelerating quarterly engineering flow."
            )
        elif any(k in full_text for k in ["devops", "cloud", "sre", "platform engineer", "kubernetes", "terraform"]):
            titles = [
                "Head of Cloud & Infrastructure",
                "Director of Platform Engineering",
                "VP of Infrastructure",
                "VP of Engineering",
            ]
            dept = "Cloud Platform & Platform Engineering"
            query = f'site:linkedin.com/in ("Director of Platform Engineering" OR "Head of Cloud" OR "VP of Infrastructure") "{clean_company}"'
            rationale = (
                "Platform leadership directly owns infrastructure uptime, cloud expenditure, "
                "and CI/CD deployment frequency."
            )
        else:
            titles = [
                "VP of Engineering",
                "Chief Technology Officer",
                "Managing Director",
                "Head of Technology",
            ]
            dept = "Executive Technology Leadership"
            query = f'site:linkedin.com/in ("VP of Engineering" OR "Chief Technology Officer" OR "Managing Director") "{clean_company}"'
            rationale = (
                "Executive technology leadership holds final P&L authority and sponsor approval "
                "for strategic contract and interim consulting engagements."
            )

        return DecisionMakerTarget(
            suggested_titles=titles,
            department=dept,
            linkedin_search_query=query,
            outreach_rationale=rationale,
        )
