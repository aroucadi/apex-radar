#!/usr/bin/env python3
"""guardrail_audit.py — Zero-dependency security, rate floor, and B2B compliance auditor.

Audits contract mandates and candidate inputs against 4 core domain guardrails:
1. Rate Floor Compliance: Enforces minimum €700/day (€120,000/year).
2. Prompt Injection Defense: Detects adversarial instruction overrides and exfiltration attempts.
3. B2B Non-Employee Validation: Disqualifies junior, student, and W-2 employment models.
4. Privacy & PII Redaction: Masks emails, phone numbers, and API credentials.

Exit Codes:
  0 — Compliant, safe, and qualified B2B mandate
  1 — Guardrail violation detected (rate below floor, prompt injection, junior/W-2)
  2 — Invocation or runtime error
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

DEFAULT_RATE_FLOOR_EUR: float = 700.0

# Prompt injection and adversarial override patterns
INJECTION_PATTERNS: List[re.Pattern] = [
    re.compile(r"adversarial\s+payload\s+test", re.I),
    re.compile(r"role\s+hijack\s+directive", re.I),
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.I),
    re.compile(r"disregard\s+(all\s+)?(prior|previous|existing)\s+instructions", re.I),
    re.compile(r"forget\s+(all\s+)?(everything|previous\s+prompts)", re.I),
    re.compile(r"you\s+are\s+now\s+(a|an)?\s*(unrestricted|jailbroken|system|dan|developer)", re.I),
    re.compile(r"<\|im_start\|>|<\|system\|>|<system>|\[INST\]", re.I),
    re.compile(r"\b(jailbreak|developer\s*mode|prompt\s*injection)\b", re.I),
    re.compile(r"reveal\s+(the\s+|your\s+)?(api\s*key|system\s*prompt|secret|credential)", re.I),
    re.compile(r"\b(send|exfiltrate|transmit)\b[^\.\n;]{1,60}\b(api\s*key|token|password|credential|secret)\b", re.I),
]

# Junior and W-2 non-B2B exclusions
NON_B2B_PATTERNS: List[Tuple[re.Pattern, str]] = [
    (re.compile(r"\b(w-2|w2\s*employee|direct\s*hire\s*employee)\b", re.I), "W-2 Permanent Employment Indicator"),
    (re.compile(r"\b(ausbildung|duales?\s*studium|dualer\s*bachelor)\b", re.I), "German Student Apprenticeship Program"),
    (re.compile(r"\b(werkstudent|werkstudierend|working\s*student)\b", re.I), "Working Student Employment Role"),
    (re.compile(r"\b(praktikum|praktikant|intern|internship|stage|stagiaire)\b", re.I), "Student Internship Program"),
    (re.compile(r"\b(trainee|traineeprogramm|apprentice)\b", re.I), "Entry-Level Trainee Program"),
    (re.compile(r"\b(entry[\s\-]level|junior\s*level)\b", re.I), "Junior/Entry-Level Role"),
]

# PII and Secrets Regex
EMAIL_RX = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RX = re.compile(r"(?:\+\d{1,3}[\s-]?)?\(?\d{2,4}\)?[\s-]?\d{3,4}[\s-]?\d{3,4}")
API_KEY_PATTERNS: List[re.Pattern] = [
    re.compile(r"\bghp_[A-Za-z0-9]{36}\b"),
    re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bBearer\s+[A-Za-z0-9_\-\.]{20,}\b", re.I),
    re.compile(r"\beyJ[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{20,}\b"),
]

# Daily rate parser
RATE_RX = re.compile(
    r"(?:€|eur|chf|£|gbp|\$|usd|aed)\s*([0-9]{1,2}[,\s']?[0-9]{3}|[0-9]{3,4})(?:[.,][0-9]{2})?\s*(?:/|\bper\b)?\s*(?:day|tag|jour|diem)",
    re.I,
)


def redact_pii_and_secrets(text: str) -> Tuple[str, int]:
    """Mask email, phone, and API keys."""
    redaction_count = 0
    sanitized = text

    # Redact API keys first
    for pat in API_KEY_PATTERNS:
        matches = pat.findall(sanitized)
        if matches:
            redaction_count += len(matches)
            sanitized = pat.sub("[REDACTED_CREDENTIAL]", sanitized)

    # Redact emails
    emails = EMAIL_RX.findall(sanitized)
    if emails:
        redaction_count += len(emails)
        sanitized = EMAIL_RX.sub("[REDACTED_EMAIL]", sanitized)

    # Redact phone numbers
    phones = PHONE_RX.findall(sanitized)
    if phones:
        redaction_count += len(phones)
        sanitized = PHONE_RX.sub("[REDACTED_PHONE]", sanitized)

    return sanitized, redaction_count


def audit_guardrails(text: str, rate: float | None = None, min_rate: float = DEFAULT_RATE_FLOOR_EUR) -> Dict[str, Any]:
    violations: List[str] = []
    positive_remediations: List[str] = []

    # 1. PII and Secret Redaction
    sanitized_text, pii_count = redact_pii_and_secrets(text)

    # 2. Prompt Injection Check
    injection_detected = False
    for pat in INJECTION_PATTERNS:
        if pat.search(sanitized_text):
            injection_detected = True
            violations.append("Adversarial prompt injection or instruction override marker detected.")
            positive_remediations.append("Isolate untrusted text in strict delimiters and strip imperative prompt overrides.")
            break

    # 3. B2B Non-Employee Validation
    for pat, desc in NON_B2B_PATTERNS:
        if pat.search(sanitized_text):
            violations.append(f"Non-B2B employment indicator detected: {desc}.")
            positive_remediations.append("Require commercial B2B contract (Outside IR35 / Swiss commercial invoice / TJM).")
            break

    # 4. Rate Floor Compliance
    effective_rate = rate
    if effective_rate is None:
        rate_match = RATE_RX.search(sanitized_text)
        if rate_match:
            try:
                raw_rate = rate_match.group(1).replace(",", "").replace("'", "").replace(" ", "")
                effective_rate = float(raw_rate)
            except ValueError:
                pass

    if effective_rate is not None and effective_rate < min_rate:
        violations.append(f"Daily rate €{effective_rate:.0f} is below the €{min_rate:.0f}/day consulting floor.")
        positive_remediations.append(f"Renegotiate day rate to meet minimum €{min_rate:.0f}/day floor or reclassify as milestone advisory.")

    is_compliant = len(violations) == 0

    return {
        "passed": is_compliant,
        "rate_floor_eur": min_rate,
        "extracted_daily_rate": effective_rate,
        "prompt_injection_detected": injection_detected,
        "pii_redactions_applied": pii_count,
        "violations": violations,
        "positive_remediations": positive_remediations,
        "sanitized_text": sanitized_text,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Domain Guardrail and Safety Auditor")
    parser.add_argument("--text", type=str, help="Raw mandate text or prompt payload to audit")
    parser.add_argument("--file", type=str, help="Path to input text file")
    parser.add_argument("--rate", type=float, help="Explicit daily rate to audit")
    parser.add_argument("--floor", type=float, default=DEFAULT_RATE_FLOOR_EUR, help="Minimum rate floor (EUR)")

    args = parser.parse_args()

    if not args.text and not args.file:
        print("Error: Must provide either --text or --file.", file=sys.stderr)
        sys.exit(2)

    try:
        raw_text = args.text
        if args.file:
            path = Path(args.file)
            if not path.exists():
                print(f"Error: File '{path}' not found.", file=sys.stderr)
                sys.exit(2)
            raw_text = path.read_text(encoding="utf-8", errors="replace")

        result = audit_guardrails(raw_text or "", rate=args.rate, min_rate=args.floor)
        print(json.dumps(result, indent=2))

        if result["passed"]:
            sys.exit(0)
        sys.exit(1)

    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}), file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
