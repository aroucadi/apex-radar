#!/usr/bin/env python3
"""synthesize_dorks.py — Candidate-driven search dork synthesizer.

Generates localized Google and ATS search dorks combining candidate competencies,
regional contracting terms, and target ATS domains (Greenhouse, Lever, Ashby).
Zero external dependencies.
"""

import argparse
import json
import sys
from typing import Dict, List

ATS_TARGET_DOMAINS: List[str] = [
    "jobs.lever.co",
    "boards.greenhouse.io",
    "jobs.ashbyhq.com",
    "apply.workable.com",
]

B2B_TERMS_BY_REGION: Dict[str, List[str]] = {
    "europe_uk": ["contract", "outside ir35", "freelance", "day rate", "daily rate"],
    "switzerland": ["contract", "freelance", "tagessatz", "chf / day", "tjm"],
    "gcc_mena": ["contract", "consulting", "consultant", "retainer", "interim"],
    "brazil": ["pj", "pessoa jurídica", "prestador de serviços", "contrato pj"],
    "global": ["contract", "freelance", "b2b", "interim", "fractional"],
}


def synthesize_dorks(role: str, country: str, skills: List[str], limit: int = 3) -> List[Dict[str, str]]:
    country_lower = country.lower().replace(" ", "_")
    terms = B2B_TERMS_BY_REGION.get(country_lower, B2B_TERMS_BY_REGION["global"])
    terms_clause = " OR ".join(f'"{t}"' for t in terms[:4])

    top_skills = skills[:3] if skills else ["Architecture", "Engineering"]
    skills_clause = " OR ".join(f'"{s}"' for s in top_skills)

    dorks: List[Dict[str, str]] = []

    # 1. ATS Direct Dorks
    ats_domains_str = " OR ".join(f"site:{d}" for d in ATS_TARGET_DOMAINS)
    ats_query = f'({ats_domains_str}) ({terms_clause}) "{role}" "{country}"'
    dorks.append({
        "category": "ats_direct",
        "country": country,
        "query": ats_query,
        "description": f"Direct ATS job board search for {role} contracts in {country}",
    })

    # 2. Enterprise B2B Executive Dorks
    exclusions = "-intern -internship -junior -estágio -trainee -entry-level"
    ent_query = f'intitle:("{role}") ({terms_clause}) ({skills_clause}) "{country}" {exclusions}'
    dorks.append({
        "category": "enterprise_b2b",
        "country": country,
        "query": ent_query,
        "description": f"Enterprise B2B contractor search for {role} in {country}",
    })

    # 3. Advisory & Fractional Dorks
    adv_query = f'("interim" OR "fractional" OR "advisor" OR "retained consultant") "{role}" "{country}"'
    dorks.append({
        "category": "advisory_retained",
        "country": country,
        "query": adv_query,
        "description": f"Retained advisory and fractional leadership search for {role} in {country}",
    })

    return dorks[:limit]


def main() -> None:
    parser = argparse.ArgumentParser(description="Candidate Search Dork Synthesizer")
    parser.add_argument("--role", type=str, default="Lead AI Delivery Architect")
    parser.add_argument("--country", type=str, default="europe_uk")
    parser.add_argument("--skills", type=str, default="GenAI,Cloud,Architecture")
    parser.add_argument("--limit", type=int, default=3)

    args = parser.parse_args()

    try:
        skills_list = [s.strip() for s in args.skills.split(",") if s.strip()]
        dorks = synthesize_dorks(args.role, args.country, skills_list, args.limit)
        print(json.dumps({"status": "success", "count": len(dorks), "dorks": dorks}, indent=2))
        sys.exit(0)
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
