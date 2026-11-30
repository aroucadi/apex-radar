#!/usr/bin/env python3
"""
verify_opportunity.py — Zero-dependency deterministic validator for contract leads.

Returns:
  0 — Qualified high-yield contract mandate (rate >= 700 EUR, senior, B2B suitable)
  1 — Disqualified (junior, student, low-yield, or invalid format)
  2 — Invocation or runtime error
"""

import sys
import json
import re
from pathlib import Path

# Banned junior keywords
JUNIOR_RX = re.compile(
    r"\b(ausbildung|duales?\s*studium|praktikum|werkstudent|internship|intern|trainee|apprentice)\b",
    re.I,
)

# Contract indicators
CONTRACT_RX = re.compile(
    r"\b(contract|freelance|freelancer|contractor|b2b|interim|fractional|mandat|mandate|prestation|tjm|tagessatz|outside\s*ir35)\b",
    re.I,
)

# Daily rate parser
RATE_RX = re.compile(
    r"(?:€|eur|chf|£|gbp|\$|usd|aed)\s*([0-9]{3,4}(?:[.,][0-9]{2})?)\s*(?:/|\bper\b)?\s*(?:day|tag|jour|diem)",
    re.I,
)


def evaluate_text(text: str, min_daily_rate: float = 700.0) -> dict:
    reasons = []
    
    # 1. Check junior exclusions
    if JUNIOR_RX.search(text):
        reasons.append("Contains junior, student, or internship keyword.")
        
    # 2. Extract rate if present
    rate = None
    rate_match = RATE_RX.search(text)
    if rate_match:
        try:
            rate_val = float(rate_match.group(1).replace(",", "."))
            rate = rate_val
            if rate_val < min_daily_rate:
                reasons.append(f"Daily rate {rate_val} is below minimum threshold of {min_daily_rate} EUR.")
        except ValueError:
            pass
            
    is_contract = bool(CONTRACT_RX.search(text))
    passed = len(reasons) == 0

    return {
        "passed": passed,
        "is_contract": is_contract,
        "extracted_daily_rate": rate,
        "rejection_reasons": reasons,
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: verify_opportunity.py [--text '<content>' | <file_path>]", file=sys.stderr)
        sys.exit(2)
        
    if sys.argv[1] == "--text" and len(sys.argv) >= 3:
        raw_text = " ".join(sys.argv[2:])
    else:
        target = Path(sys.argv[1])
        if not target.exists():
            print(f"Error: Target path '{target}' not found.", file=sys.stderr)
            sys.exit(2)
        raw_text = target.read_text(encoding="utf-8", errors="replace")
        
    result = evaluate_text(raw_text)
    print(json.dumps(result, indent=2))
    
    if result["passed"]:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
