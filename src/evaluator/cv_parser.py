"""CV and LinkedIn Profile Extraction Engine for Any Profession & Workplace Preference."""

import io
import json
import logging
import re
import uuid
from typing import BinaryIO

from src.config import settings
from src.models.user_profile import TargetPersona, UserProfile

logger = logging.getLogger(__name__)

# Heuristic skill vocabulary across Tech, Audit, Finance, Legal, and Operations
HEURISTIC_SKILLS = [
    # Audit, Governance, Risk & Finance
    "Internal Audit", "SOX", "Sarbanes-Oxley", "Risk Assessment", "IFRS",
    "Financial Reporting", "Corporate Governance", "Compliance", "Due Diligence",
    "Fraud Investigation", "Internal Controls", "AML", "KYC", "Treasury",
    # AI & Data
    "AI", "GenAI", "LLM", "Agentic", "MCP", "Model Context Protocol",
    "Data Science", "Machine Learning", "MLOps", "PyTorch", "Vector DB",
    # Engineering & Cloud
    "Python", "TypeScript", "React", "Node.js", "Java", "Go", "Rust", "C#",
    "Kubernetes", "Docker", "AWS", "GCP", "Azure", "Terraform", "CI/CD",
    # Operations & Leadership
    "Agile", "Scrum", "SAFe", "LeSS", "Kanban", "Jira", "Confluence",
    "Delivery Lead", "VP Engineering", "Product Management", "Program Director",
]


class CVParser:
    """Parses resumes (PDF, TXT, MD) and LinkedIn profiles for any professional into calibrated UserProfiles."""

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.gemini_api_key
        self.client = None

        if self.api_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Could not initialize Gemini Client for CV parser: {e}")

    @staticmethod
    def extract_text_from_pdf(file_bytes: bytes) -> str:
        """Extract plain text from uploaded PDF bytes."""
        try:
            import pypdf
            reader = pypdf.PdfReader(io.BytesIO(file_bytes))
            text_pages = [page.extract_text() or "" for page in reader.pages]
            return "\n\n".join(text_pages).strip()
        except Exception as e:
            logger.error(f"Error reading PDF: {e}")
            return ""

    def parse_profile(self, text: str, user_id: str | None = None) -> UserProfile:
        """Parse raw resume text into a calibrated UserProfile."""
        clean_text = text.strip()
        uid = user_id or f"usr_{uuid.uuid4().hex[:12]}"

        if self.client and len(clean_text) > 100:
            try:
                return self._parse_with_gemini(clean_text, uid)
            except Exception as e:
                logger.warning(f"Gemini CV parsing failed: {e}. Using deterministic fallback.")

        return self._parse_fallback(clean_text, uid)

    def _parse_with_gemini(self, text: str, uid: str) -> UserProfile:
        prompt = f"""
You are an executive talent agent and resume parsing system.
Extract the candidate's professional DNA from the following resume or LinkedIn profile for ANY industry (Engineering, Audit, Finance, Legal, Healthcare, Operations, AI):

Resume Text:
\"\"\"{text[:6000]}\"\"\"

Output Instructions:
Respond ONLY with a valid JSON object matching this schema:
{{
  "name": "Candidate's full name",
  "headline": "A sharp professional headline (e.g. Senior Internal Audit Director, Cloud Architect, VP Delivery)",
  "location": "Candidate's location and regional mobility",
  "years_experience": "Estimated total years of experience (e.g. 8+, 10+, 15+)",
  "target_industry": "One of 'Finance & Audit', 'AI & Data', 'Engineering & Cloud', 'Operations & Management', 'Healthcare', 'Legal & Governance', 'General'",
  "preferred_workplace": [<subset of 'remote', 'hybrid', 'onsite'>],
  "preferred_contract_types": [<subset of 'contract', 'freelance', 'permanent', 'interim', 'fractional'>],
  "target_day_rate_eur": <reasonable market daily rate in EUR, float>,
  "target_annual_salary_eur": <reasonable market annual salary in EUR, float>,
  "core_competencies": [<top 8-12 core professional competencies and skills>],
  "flagship_achievements": [<2-4 quantified flagship accomplishments from their career>],
  "previous_clients_employers": [<notable past employers or clients>],
  "preferred_regions": ["switzerland", "europe_uk", "gcc_mena", "global"],
  "target_personas": {{
    "Primary Target Role": {{
      "title": "Exact title of primary target role",
      "focus": "Core domain of impact",
      "keywords": ["kw1", "kw2", "kw3"]
    }},
    "Secondary Target Role": {{
      "title": "Exact title of secondary target role",
      "focus": "Secondary functional domain",
      "keywords": ["kw1", "kw2"]
    }}
  }}
}}
"""
        response = self.client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        data = json.loads(response.text)

        personas = {}
        for k, p in data.get("target_personas", {}).items():
            personas[k] = TargetPersona(
                title=p.get("title", k),
                focus=p.get("focus", ""),
                keywords=p.get("keywords", []),
            )

        return UserProfile(
            user_id=uid,
            name=data.get("name", "Candidate"),
            headline=data.get("headline", "Independent Consultant"),
            location=data.get("location", "Europe / Remote"),
            years_experience=str(data.get("years_experience", "10+")),
            target_industry=data.get("target_industry", "General"),
            preferred_workplace=data.get("preferred_workplace", ["remote", "hybrid", "onsite"]),
            preferred_contract_types=data.get("preferred_contract_types", ["contract", "freelance", "permanent"]),
            target_day_rate_eur=float(data.get("target_day_rate_eur", 750.0)),
            target_annual_salary_eur=float(data.get("target_annual_salary_eur", 120000.0)),
            core_competencies=data.get("core_competencies", []),
            flagship_achievements=data.get("flagship_achievements", []),
            previous_clients_employers=data.get("previous_clients_employers", []),
            preferred_regions=data.get("preferred_regions", ["switzerland", "europe_uk", "gcc_mena", "global"]),
            target_personas=personas,
            raw_cv_text=text[:3000],
        )

    def _parse_fallback(self, text: str, uid: str) -> UserProfile:
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        name = lines[0] if lines else "Independent Consultant"
        if len(name) > 40 or any(c in name for c in ["@", "http", "/", "\\"]):
            name = "Independent Consultant"

        headline = lines[1] if len(lines) > 1 and len(lines[1]) < 80 else "Senior Professional & Consultant"

        # Detect skills from vocabulary
        detected_skills = []
        for s in HEURISTIC_SKILLS:
            if re.search(r"\b" + re.escape(s) + r"\b", text, re.I):
                detected_skills.append(s)

        # Detect industry
        if any(w in text.lower() for w in ["audit", "sox", "ifrs", "risk", "compliance", "accounting"]):
            industry = "Finance & Audit"
            headline = headline if "audit" in headline.lower() else "Senior Internal Audit & Risk Director"
        elif any(w in text.lower() for w in ["ai", "genai", "llm", "machine learning"]):
            industry = "AI & Data"
        elif any(w in text.lower() for w in ["software", "cloud", "developer", "kubernetes"]):
            industry = "Engineering & Cloud"
        else:
            industry = "General"

        # Detect experience years
        exp_match = re.search(r"\b(\d{1,2})\+?\s*years(?:\s*of\s*experience)?\b", text, re.I)
        years_exp = f"{exp_match.group(1)}+" if exp_match else "10+"

        # Detect achievements
        bullet_lines = [l for l in lines if l.startswith(("-", "•", "*", "–")) or any(m in l.lower() for m in ["%", "million", "cut", "increased", "led", "architected", "audit"])]
        flagship = [b.lstrip("-•*– ").strip() for b in bullet_lines[:3]] if bullet_lines else [
            "Steered strategic initiatives across enterprise stakeholders",
            "Improved compliance and operational execution with quantified efficiency"
        ]

        personas = {
            "Lead Role": TargetPersona(
                title=headline,
                focus=f"{industry} leadership and strategic execution.",
                keywords=[s.lower() for s in detected_skills[:5]] or ["leadership", "strategy"],
            )
        }

        return UserProfile(
            user_id=uid,
            name=name,
            headline=headline,
            location="Europe / Remote",
            years_experience=years_exp,
            target_industry=industry,
            preferred_workplace=["remote", "hybrid", "onsite"],
            preferred_contract_types=["contract", "freelance", "permanent"],
            target_day_rate_eur=750.0,
            target_annual_salary_eur=120000.0,
            core_competencies=detected_skills[:10] or ["Strategic Governance", "Risk Assessment", "Operational Execution"],
            flagship_achievements=flagship,
            previous_clients_employers=[],
            preferred_regions=["switzerland", "europe_uk", "gcc_mena", "global"],
            target_personas=personas,
            raw_cv_text=text[:2000],
        )

    @staticmethod
    def get_demo_profiles() -> dict[str, UserProfile]:
        """Provides instant pre-built profiles across diverse professions and workplace modes."""
        return {
            "alaa-roucadi": UserProfile(
                user_id="alaa-roucadi",
                name="Alaa Eddine Roucadi",
                headline="Technical Delivery Lead & Senior Agile Coach | AI-Augmented SDLC & Scaled Delivery",
                location="Nice, France (100% Remote / Hybrid across Europe, Switzerland & GCC)",
                years_experience="10+",
                target_industry="AI & Data",
                preferred_workplace=["remote", "hybrid"],
                preferred_contract_types=["contract", "freelance", "b2b", "fractional"],
                target_day_rate_eur=750.0,
                target_annual_salary_eur=140000.0,
                core_competencies=[
                    "AI-Augmented SDLC", "Agentic Jira Workflows", "MCP Integrations",
                    "SAFe & LeSS", "Enterprise Banking", "Clean Architecture", "Alignify Creator"
                ],
                flagship_achievements=[
                    "Led enterprise agile operating model and digital platform delivery for SwissCaution (Nyon, Switzerland), orchestrating LeSS adoption across multi-disciplinary squads for Swiss digital rental guarantee platforms",
                    "Architected agentic GenAI workflows in Jira & Confluence, cutting refinement cycle time by 40%",
                    "Engineered Model Context Protocol (MCP) integrations connecting Jira context to developer coding agents",
                ],
                previous_clients_employers=["SwissCaution (Nyon)", "Wemanity / Tier-1 Bank", "Axel Springer", "Amadeus"],
                preferred_regions=["switzerland", "europe_uk", "gcc_mena", "global"],
                target_personas={
                    "AI Delivery Lead": TargetPersona(
                        title="AI Delivery Lead / GenAI Program Director",
                        focus="Bridging GenAI models into enterprise production delivery and agile flow.",
                        keywords=["ai delivery", "genai", "delivery lead", "llm delivery", "ai lead"]
                    ),
                    "Enterprise Agile Coach": TargetPersona(
                        title="Enterprise Agile & Scaling Coach (FinTech / Banking)",
                        focus="Scaled delivery operating models (SAFe, LeSS) in regulated enterprise environments.",
                        keywords=["safe", "less", "agile coach", "pi planning", "banking"]
                    )
                },
                is_demo=True,
            ),
            "sophie-mercier": UserProfile(
                user_id="sophie-mercier",
                name="Sophie Mercier",
                headline="Senior Internal Audit & Risk Governance Director",
                location="Geneva / Zurich, Switzerland (On-Site & Hybrid Swiss Mandates)",
                years_experience="14+",
                target_industry="Finance & Audit",
                preferred_workplace=["onsite", "hybrid"],
                preferred_contract_types=["permanent", "interim", "contract"],
                target_day_rate_eur=1250.0,
                target_annual_salary_eur=180000.0,
                core_competencies=[
                    "Internal Audit", "SOX 404 Compliance", "Enterprise Risk Management (ERM)",
                    "IFRS & Swiss GAAP", "FINMA Regulatory Governance", "Fraud Prevention & Forensic Audit",
                    "Audit Committee Reporting", "Internal Controls"
                ],
                flagship_achievements=[
                    "Directed global internal audit and SOX 404 readiness for Swiss banking group, resolving 32 critical audit findings ahead of FINMA inspection",
                    "Streamlined European internal audit testing workflows, cutting external audit reliance fees by CHF 450,000",
                    "Led multi-jurisdictional fraud investigation recovering CHF 1.2M in corporate assets",
                ],
                previous_clients_employers=["UBS Wealth Management", "PwC Switzerland", "Pictet & Cie"],
                preferred_regions=["switzerland", "europe_uk"],
                target_personas={
                    "Audit Director": TargetPersona(
                        title="Head of Internal Audit / Audit Director",
                        focus="Leading independent internal audit appraisals, risk governance, and regulatory reporting.",
                        keywords=["internal audit", "head of audit", "sox", "risk governance", "finma", "compliance"]
                    ),
                    "Risk & Controls Lead": TargetPersona(
                        title="Senior Internal Controls & SOX Manager",
                        focus="Designing and testing internal financial controls and risk frameworks.",
                        keywords=["internal controls", "sox 404", "risk manager", "erm"]
                    )
                },
                is_demo=True,
            ),
            "marcus-thorne": UserProfile(
                user_id="marcus-thorne",
                name="Marcus Thorne",
                headline="Fractional VP of Engineering & Cloud Transformation Director",
                location="London, UK (Outside IR35 Remote Mandates)",
                years_experience="15+",
                target_industry="Engineering & Cloud",
                preferred_workplace=["remote"],
                preferred_contract_types=["contract", "freelance", "fractional"],
                target_day_rate_eur=950.0,
                target_annual_salary_eur=160000.0,
                core_competencies=[
                    "Engineering Leadership", "AWS Multi-Account", "FinOps",
                    "Microservices Migration", "SOC2 / ISO 27001", "Developer Experience"
                ],
                flagship_achievements=[
                    "Scaled engineering organization from 15 to 80 distributed engineers across EMEA with zero attrition during Series B",
                    "Executed monolithic to AWS serverless migration cutting release cycle from 3 weeks to multiple daily deployments",
                ],
                previous_clients_employers=["Deliveroo Scaleup", "London FinTech Bank", "Capgemini UK"],
                preferred_regions=["europe_uk", "global"],
                target_personas={
                    "Fractional VP Eng": TargetPersona(
                        title="Fractional VP of Engineering / Interim CTO",
                        focus="Interim technical executive steering scaleup architecture, hiring, and delivery predictability.",
                        keywords=["vp engineering", "interim cto", "head of engineering", "fractional"]
                    )
                },
                is_demo=True,
            ),
            "alex-tan": UserProfile(
                user_id="alex-tan",
                name="Alex Tan",
                headline="Fractional CISO & APAC Cybersecurity Governance Advisor",
                location="Singapore (Fractional & Advisory Mandates · APAC)",
                years_experience="16+",
                target_industry="Cybersecurity & Risk",
                preferred_workplace=["hybrid", "remote"],
                preferred_contract_types=["fractional", "contract", "advisory"],
                target_day_rate_eur=1150.0,
                target_annual_salary_eur=220000.0,
                core_competencies=[
                    "Virtual CISO", "MAS TRM Guidelines", "Zero Trust Architecture",
                    "FinTech Cloud Security (AWS/GCP)", "SOC2 Type II & ISO 27001",
                    "Threat Modeling & SecOps", "Board Cyber Risk Reporting", "Third-Party Risk Management (TPRM)"
                ],
                flagship_achievements=[
                    "Served as Fractional CISO for 3 licensed Singapore FinTech scaleups, securing full MAS Technology Risk Management (TRM) compliance with zero audit findings ahead of regulatory licensing",
                    "Architected Zero-Trust cloud security baseline across AWS multi-account infrastructure for ASEAN digital banking platform, reducing incident response MTTR by 60%",
                    "Established board-level cybersecurity governance, TPRM framework, and PDPA privacy controls across 12 Asian markets",
                ],
                previous_clients_employers=["DBS Bank FinTech Lab", "Grab Financial Group", "Standard Chartered Singapore"],
                preferred_regions=["singapore", "apac", "global"],
                target_personas={
                    "Fractional CISO": TargetPersona(
                        title="Fractional CISO / Virtual CISO Advisory Lead",
                        focus="Executive cybersecurity governance, MAS regulatory compliance, and cloud threat de-risking for FinTech scaleups.",
                        keywords=["ciso", "fractional ciso", "mas trm", "cybersecurity", "security architect", "virtual ciso"]
                    ),
                    "Security Architecture Lead": TargetPersona(
                        title="Principal Cloud Security & Zero-Trust Architect",
                        focus="Designing and governing resilient cloud infrastructure security and automated DevSecOps pipelines.",
                        keywords=["cloud security", "zero trust", "devsecops", "aws security", "soc2"]
                    )
                },
                is_demo=True,
            ),
            "mamadiu-ba": UserProfile(
                user_id="mamadiu-ba",
                name="Mamadiu Ba",
                headline="Senior IT Auditor & SOX Compliance Director | LGPD & BACEN Governance",
                location="Rio de Janeiro, Brazil (PJ Mandates · Brazil & LATAM)",
                years_experience="14+",
                target_industry="Finance & Audit",
                preferred_workplace=["hybrid", "remote"],
                preferred_contract_types=["contract", "b2b", "fractional"],
                target_day_rate_eur=550.0,
                target_annual_salary_eur=110000.0,
                core_competencies=[
                    "IT Audit", "SOX / ITGC Compliance", "LGPD Data Privacy",
                    "BACEN Resolução 4893", "COBIT & COSO", "Risk Assessment",
                    "Internal Controls", "Cybersecurity Governance", "Cloud Audit (AWS/Azure)"
                ],
                flagship_achievements=[
                    "Directed IT General Controls (ITGC) and SOX 404 audit readiness across cloud banking platforms at Itaú Unibanco and Stone, resolving 28 high-risk findings prior to external auditor review",
                    "Structured comprehensive LGPD compliance architecture and vendor risk management program for major Brazilian energy conglomerate in Rio de Janeiro",
                    "Led IT governance alignment with Central Bank of Brazil (BACEN Resolução 4893) for digital credit institution with zero regulatory sanctions",
                ],
                previous_clients_employers=["Itaú Unibanco", "Stone Pagamentos", "Petrobras", "PwC Brasil"],
                preferred_regions=["brazil", "latam", "global"],
                target_personas={
                    "Head of IT Audit": TargetPersona(
                        title="Head of IT Audit / Senior ITGC Lead",
                        focus="Steering independent IT audits, SOX 404 ITGC reviews, and BACEN compliance.",
                        keywords=["it audit", "sox", "itgc", "bacen", "internal controls", "cobit", "lgpd"]
                    ),
                    "Risk & Compliance Director": TargetPersona(
                        title="IT Risk & Data Governance Director",
                        focus="Designing IT risk governance and data protection frameworks under LGPD.",
                        keywords=["risk governance", "lgpd", "compliance", "erm"]
                    )
                },
                is_demo=True,
            ),
            "mei-ling-chen": UserProfile(
                user_id="mei-ling-chen",
                name="Mei-Ling Chen",
                headline="Principal Semiconductor Firmware & Embedded Systems Architect",
                location="Hsinchu / Taipei, Taiwan (B2B Engineering Advisory · APAC)",
                years_experience="15+",
                target_industry="Engineering & Hardware",
                preferred_workplace=["hybrid", "remote"],
                preferred_contract_types=["contract", "b2b", "advisory"],
                target_day_rate_eur=650.0,
                target_annual_salary_eur=130000.0,
                core_competencies=[
                    "Semiconductor Firmware", "RISC-V & ARM Architecture", "Embedded Linux",
                    "PCIe / NVMe Drivers", "ASIC Bringup", "RTOS", "Hardware Security", "ISO 26262"
                ],
                flagship_achievements=[
                    "Architected secure low-latency PCIe Gen5 firmware stack for high-performance AI accelerator chips at Hsinchu Science Park",
                    "Spearheaded ARM TrustZone and root-of-trust hardware security integration across 4 million deployed smart IoT controllers",
                    "Led technical bring-up of advanced RISC-V automotive embedded platform achieving ISO 26262 ASIL-D safety compliance",
                ],
                previous_clients_employers=["TSMC Design Center", "MediaTek", "Foxconn Advanced Research", "Realtek"],
                preferred_regions=["taiwan", "apac", "global"],
                target_personas={
                    "Principal Firmware Architect": TargetPersona(
                        title="Principal Firmware & Embedded Architect",
                        focus="Low-level firmware architecture, silicon bringup, and hardware security.",
                        keywords=["firmware", "embedded", "risc-v", "arm", "pcie", "asic", "semiconductor"]
                    ),
                    "Hardware Security Lead": TargetPersona(
                        title="Silicon Security & RTOS Systems Lead",
                        focus="Hardened embedded OS, TrustZone, and secure boot architectures.",
                        keywords=["trustzone", "rtos", "hardware security", "device drivers"]
                    )
                },
                is_demo=True,
            ),
        }
