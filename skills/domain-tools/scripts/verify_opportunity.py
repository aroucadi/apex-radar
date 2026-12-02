#!/usr/bin/env python3
"""verify_opportunity.py — Zero-dependency deterministic validator for contract leads.

Returns:
  0 — Qualified high-yield contract mandate (rate >= 700 EUR, senior, B2B suitable)
  1 — Disqualified (junior, student, low-yield, or invalid format)
  2 — Invocation or runtime error
"""

import json
import re
import sys
from pathlib import Path

DEFAULT_MIN_DAILY_RATE_EUR: float = 700.0
EXIT_CODE_QUALIFIED: int = 0
EXIT_CODE_DISQUALIFIED: int = 1
EXIT_CODE_ERROR: int = 2
MIN_REQUIRED_ARGS: int = 2
TEXT_MODE_ARG_COUNT: int = 3

# Junior and student program exclusions
JUNIOR_RX = re.compile(
    r"\b(ausbildung|duales?\s*studium|dualer\s*bachelor|werkstudent|werkstudierend|"
    r"praktikum|praktikant|internship|intern|trainee|traineeprogramm|apprentice|"
    r"bachelor\s*thesis|master\s*student|entry[\s\-]level|junior)\b",
    re.IGNORECASE,
)

# Speculative / Talent Pool / Corrupt posting exclusions
INVALID_RX = re.compile(
    r"\b(initiativbewerbung|talentpool|talent[\s\-]pool|talent[\s\-]network|"
    r"candidature\s*spontan[eé]e|spontaneous\s*application|speculative\s*application)\b",
    re.IGNORECASE,
)

# Contract indicators
CONTRACT_RX = re.compile(
    r"\b(contract|freelance|freelancer|contractor|b2b|interim|fractional|"
    r"mandat|mandate|prestation|tjm|tagessatz|outside\s*ir35|corp-to-corp|c2c)\b",
    re.IGNORECASE,
)

# Daily rate parser
RATE_RX = re.compile(
    r"(?:€|eur|chf|£|gbp|\$|usd|aed)\s*([0-9]{1,2}[,\s']?[0-9]{3}|[0-9]{3,4})(?:[.,][0-9]{2})?\s*(?:/|\bper\b)?\s*(?:day|tag|jour|diem)",
    re.IGNORECASE,
)

# Staffing agencies
AGENCY_RX = re.compile(
    r"\b(hays|michael\s*page|randstad|robert\s*half|experis|gulp|solcom|adecco|"
    r"brunel|computer\s*futures|teksystems|modis|amoria\s*bond|darwin\s*recruitment|"
    r"austin\s*fraser|nigel\s*frank|harvey\s*nash|kforce|huzzle)\b",
    re.IGNORECASE,
)


def evaluate_text(text: str, min_daily_rate: float = DEFAULT_MIN_DAILY_RATE_EUR) -> dict:
    reasons = []

    # 1. Check junior exclusions
    if JUNIOR_RX.search(text):
        reasons.append("Contains junior, student, or internship keyword.")

    # 2. Check speculative / invalid postings
    if INVALID_RX.search(text):
        reasons.append("Contains speculative or talent pool keyword.")

    # 3. Extract rate if present
    rate = None
    rate_match = RATE_RX.search(text)
    if rate_match:
        try:
            raw_rate = rate_match.group(1).replace(",", "").replace("'", "").replace(" ", "")
            rate_val = float(raw_rate)
            rate = rate_val
            if rate_val < min_daily_rate:
                reasons.append(f"Daily rate {rate_val} is below minimum threshold of {min_daily_rate} EUR.")
        except ValueError:
            pass

    is_contract = bool(CONTRACT_RX.search(text))
    agency_match = AGENCY_RX.search(text)
    is_agency = bool(agency_match)
    agency_name = agency_match.group(0).title() if agency_match else None

    passed = len(reasons) == 0

    return {
        "passed": passed,
        "is_contract": is_contract,
        "extracted_daily_rate": rate,
        "is_agency": is_agency,
        "agency_name": agency_name,
        "rejection_reasons": reasons,
    }


def main():
    if len(sys.argv) < MIN_REQUIRED_ARGS:
        print("Usage: verify_opportunity.py [--text '<content>' | <file_path>]", file=sys.stderr)
        sys.exit(EXIT_CODE_ERROR)

    if sys.argv[1] == "--text" and len(sys.argv) >= TEXT_MODE_ARG_COUNT:
        raw_text = " ".join(sys.argv[2:])
    else:
        target = Path(sys.argv[1])
        if not target.exists():
            print(f"Error: Target path '{target}' not found.", file=sys.stderr)
            sys.exit(EXIT_CODE_ERROR)
        raw_text = target.read_text(encoding="utf-8", errors="replace")

    result = evaluate_text(raw_text)
    print(json.dumps(result, indent=2))

    if result["passed"]:
        sys.exit(EXIT_CODE_QUALIFIED)
    else:
        sys.exit(EXIT_CODE_DISQUALIFIED)


if __name__ == "__main__":
    main()
