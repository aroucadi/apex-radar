#!/usr/bin/env python3
"""Executive Strike & Negotiation Coach Script.

Evaluates contract mandate leverage, infers economic buyer persona,
and synthesizes a 4-part strike proposal. Zero external dependencies.
"""

import argparse
import json
import sys
from typing import Any, Dict, List


def evaluate_leverage(age_days: int, is_agency: bool, base_rate: float) -> Dict[str, Any]:
    """Calculate negotiation leverage tier and suggested bid rate."""
    if age_days > 180:
        return {
            "urgency_tier": "ghost_risk",
            "urgency_badge": "Ghost Job Risk (Age > 180d)",
            "rate_headroom_pct": 0.0,
            "suggested_bid_eur": base_rate,
            "is_ghost_risk": True,
            "leverage_score": 35,
        }
    if is_agency:
        return {
            "urgency_tier": "agency_intermediary",
            "urgency_badge": "Agency Mandate (Margin Shield Active)",
            "rate_headroom_pct": 5.0,
            "suggested_bid_eur": round(base_rate * 1.05, 2),
            "is_ghost_risk": False,
            "leverage_score": 60,
        }
    if age_days < 3:
        return {
            "urgency_tier": "immediate_strike",
            "urgency_badge": "Immediate Strike (Fresh < 72h)",
            "rate_headroom_pct": 10.0,
            "suggested_bid_eur": round(base_rate * 1.10, 2),
            "is_ghost_risk": False,
            "leverage_score": 75,
        }
    if 30 <= age_days <= 90:
        return {
            "urgency_tier": "acute_desperation",
            "urgency_badge": "Acute Desperation (Unfilled 30-90d)",
            "rate_headroom_pct": 25.0,
            "suggested_bid_eur": round(base_rate * 1.25, 2),
            "is_ghost_risk": False,
            "leverage_score": 88,
        }
    return {
        "urgency_tier": "standard_bid",
        "urgency_badge": "Standard Enterprise Bid",
        "rate_headroom_pct": 5.0,
        "suggested_bid_eur": round(base_rate * 1.05, 2),
        "is_ghost_risk": False,
        "leverage_score": 65,
    }


def identify_economic_buyer(title: str, company: str, is_agency: bool, agency_name: str) -> Dict[str, Any]:
    """Determine target economic sponsor and LinkedIn X-Ray query."""
    clean_company = company.replace('"', '').replace("'", "")
    if is_agency:
        return {
            "department": "Executive Staffing & Practice Management",
            "suggested_titles": [
                "Practice Lead",
                "Managing Consultant",
                "Principal Recruitment Consultant",
                "Account Director",
            ],
            "linkedin_xray": f'site:linkedin.com/in ("Practice Lead" OR "Managing Consultant") "{agency_name}"',
            "rationale": "Practice leads hold exclusive client placement authority; briefing them directly bypasses ATS resume parsing.",
        }

    lower_title = title.lower()
    if any(k in lower_title for k in ["audit", "sox", "itgc", "compliance", "risk"]):
        return {
            "department": "Internal Audit, Risk & Regulatory Governance",
            "suggested_titles": [
                "Chief Audit Executive",
                "VP of Internal Audit",
                "Chief Risk Officer",
            ],
            "linkedin_xray": f'site:linkedin.com/in ("Chief Audit Executive" OR "VP of Internal Audit" OR "Chief Risk Officer") "{clean_company}"',
            "rationale": "Audit leadership holds dedicated advisory reserves to clear external regulatory and control findings.",
        }
    if any(k in lower_title for k in ["security", "ciso", "infosec", "secops", "cyber"]):
        return {
            "department": "Information Security & Cyber Defense",
            "suggested_titles": [
                "CISO (Chief Information Security Officer)",
                "VP of Information Security",
                "Director of Cyber Risk",
            ],
            "linkedin_xray": f'site:linkedin.com/in ("CISO" OR "VP of Information Security" OR "Head of Security") "{clean_company}"',
            "rationale": "Security executives maintain discretionary advisory budgets to remediate critical audit deficiencies.",
        }
    if any(k in lower_title for k in ["ai", "genai", "data", "ml", "machine learning", "llm"]):
        return {
            "department": "AI Architecture & Engineering",
            "suggested_titles": [
                "VP of Engineering",
                "Chief Data Officer",
                "Head of AI Platform",
            ],
            "linkedin_xray": f'site:linkedin.com/in ("VP of Engineering" OR "Chief Data Officer" OR "Head of AI") "{clean_company}"',
            "rationale": "Engineering heads own delivery velocity and model latency SLAs, needing veteran execution capacity.",
        }
    return {
        "department": "Executive Technology Leadership",
        "suggested_titles": [
            "VP of Engineering",
            "Chief Technology Officer",
            "Head of Technology",
        ],
        "linkedin_xray": f'site:linkedin.com/in ("VP of Engineering" OR "Chief Technology Officer") "{clean_company}"',
        "rationale": "Technology officers control discretionary consulting P&L for mission-critical architectural initiatives.",
    }


def build_strike_pack(title: str, company: str, rate: float, buyer: Dict[str, Any]) -> Dict[str, Any]:
    """Generate 4-part strike proposal."""
    monthly = rate * 20
    six_month = rate * 110

    inmail = (
        f"Noticed your team is scaling {title} initiatives at {company}. "
        "We recently unblocked a parallel enterprise architectural transition, achieving production stability in 30 days."
    )
    b2b_proposal = (
        f"We engage as an interim Principal Technical Advisor to audit architectural bottlenecks, "
        f"stabilize core delivery pipelines, and institute repeatable engineering standards at {company} within 60 days."
    )
    commercial_terms = {
        "day_rate_eur": rate,
        "monthly_billing_eur": monthly,
        "six_month_value_eur": six_month,
        "contract_modality": "B2B Commercial Consulting (Outside IR35 / Commercial Invoicing)",
        "billing_cycle": "Bi-weekly sprint billing on 10-day cycles",
    }
    attack_questions = [
        f"How are you currently isolating deployment backpressure across {title} delivery squads?",
        "What is your target recovery time objective (RTO) during unexpected integration outages?",
        "How is cross-functional technical debt prioritized against quarterly regulatory commitments?",
    ]

    return {
        "inmail_hook": inmail,
        "b2b_proposal": b2b_proposal,
        "commercial_terms": commercial_terms,
        "attack_questions": attack_questions,
        "economic_buyer": buyer,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Strike & Negotiation Coach")
    parser.add_argument("--title", type=str, default="Senior AI Delivery Architect")
    parser.add_argument("--company", type=str, default="Enterprise Client")
    parser.add_argument("--rate", type=float, default=1000.0)
    parser.add_argument("--age-days", type=int, default=2)
    parser.add_argument("--is-agency", action="store_true")
    parser.add_argument("--agency-name", type=str, default="Recruitment Partner")
    parser.add_argument("--json", type=str, help="Optional raw JSON file input")

    args = parser.parse_args()

    try:
        title = args.title
        company = args.company
        rate = args.rate
        age_days = args.age_days
        is_agency = args.is_agency
        agency_name = args.agency_name

        if args.json:
            with open(args.json, "r", encoding="utf-8") as f:
                data = json.load(f)
                title = data.get("title", title)
                company = data.get("company", company)
                rate = float(data.get("daily_rate_eur", rate))
                age_days = int(data.get("age_days", age_days))
                is_agency = bool(data.get("is_agency", is_agency))
                agency_name = data.get("agency_name", agency_name)

        leverage = evaluate_leverage(age_days, is_agency, rate)
        effective_rate = leverage["suggested_bid_eur"]
        buyer = identify_economic_buyer(title, company, is_agency, agency_name)
        strike_pack = build_strike_pack(title, company, effective_rate, buyer)

        output = {
            "status": "success",
            "leverage": leverage,
            "strike_pack": strike_pack,
        }

        print(json.dumps(output, indent=2))
        if leverage["is_ghost_risk"]:
            sys.exit(1)
        sys.exit(0)

    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
