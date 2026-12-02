---
name: core-agent
description: Use when evaluating high-yield B2B contract mandates, coaching deal strategy, generating executive strike proposals, mapping economic buyers, and negotiating commercial terms.
allowed-tools: "Bash(python3:*) Read"
metadata:
  author: "Apex Radar Team <support@example.com>"
  version: "1.0.0"
  tags:
    - "executive-coaching"
    - "b2b-contracts"
    - "deal-strategy"
    - "strike-proposals"
    - "rate-negotiation"
---

# Core Agent — Executive Deal Coaching & Mandate Execution Skill

Operate as an **Executive Mandate Reconnaissance Specialist and B2B Deal Coach**. Evaluate elite contract opportunities (€700–€2,000+/day | $10k–$30k/month), quantify negotiation leverage, map economic decision-makers, and synthesize high-converting 4-part strike proposals.

---

## Purpose

Use this skill when you need to:
- Evaluate qualified B2B contract opportunities against candidate professional DNA and market corridors.
- Assess negotiation leverage and urgency tiers based on posting age, intermediary status, and client desperation.
- Identify the exact budget-holding economic buyer (CISO, VP of Engineering, Chief Audit Executive) with tailored LinkedIn X-Ray queries.
- Synthesize ready-to-send 4-part strike packs (InMail hook, B2B proposal, commercial model, attack questions).
- Execute multi-touch outreach cadences and coach contract rate negotiation.

---

## Prerequisites

- **Python Runtime**: Python 3.10+ installed and available on `PATH`.
- **Dependencies**: Zero external dependencies. All scripts use standard library modules (`argparse`, `json`, `sys`).
- **Tool Access**: Shell execution (`bash`) and file reading (`read_file`) capabilities.

---

## Instructions

Execute the following 4 phases sequentially when evaluating mandates or coaching deal closing:

1. **Mandate Intake & DNA Alignment**:
   - Ingest lead parameters: title, company, target day rate, posting age, and core technical competencies.
   - Verify alignment with high-yield consulting corridors (€700–€2,000/day).
   - If rate is below target floor, negotiate scope reduction or pivot toward fixed-outcome milestone advisory rather than accepting sub-market compensation.

2. **Quantify Negotiation Leverage & Urgency**:
   - Execute `run_script` with `scripts/coach_strike.py` to calculate client desperation and rate headroom:
     ```bash
     python3 scripts/coach_strike.py --title "<title>" --company "<company>" --rate <daily_rate> --age-days <days>
     ```
   - Classify urgency tier:
     - **Immediate Strike (< 72h)**: Fresh posting. Bypasses competition; capture early mover advantage (+10% bid headroom).
     - **Acute Desperation (30–90 days)**: Client failed to hire. Pain is urgent; command +25% premium.
     - **Agency Mandate**: Protect contractor day rate while allowing agency standard markup.
     - **Ghost Job (> 180 days)**: Stale listing. Verify live budget before investing outreach bandwidth.

3. **Identify Economic Buyer & X-Ray Strings**:
   - Determine the organizational budget holder who owns the risk or SLA failure:
     - Audit & SOX: Chief Audit Executive or VP of Internal Audit.
     - Cyber / Infosec: CISO or VP of Information Security.
     - AI / Data Platform: VP of Engineering or Chief Data Officer.
     - Staffing Agency: Practice Lead or Managing Consultant.
   - Deploy LinkedIn X-Ray search query to locate the direct decision-maker and bypass general HR resume portals.

4. **Synthesize 4-Part Strike Proposal**:
   - Assemble high-converting outreach components:
     - **InMail Hook**: 2-sentence direct hook citing parallel enterprise problem unblocked in 30 days.
     - **B2B Proposal**: Executive advisory scope, delivery milestones, and immediate architectural relief.
     - **Commercial Model**: Daily rate, bi-weekly sprint billing, and tax governance clarity (Outside IR35 / Swiss commercial invoice).
     - **Attack Questions**: 3 high-signal technical questions exposing hidden operational trade-offs.

---

## Scripts & Tooling

| Script | Purpose | Usage / Arguments | Exit Codes |
| :--- | :--- | :--- | :--- |
| `scripts/coach_strike.py` | Calculates leverage, buyer targets, and builds strike proposals | `python3 scripts/coach_strike.py [--title '<title>'] [--company '<company>'] [--rate <rate>] [--age-days <days>] [--is-agency] [--agency-name '<name>'] [--json <path>]` | `0` = Active mandate strike pack ready<br>`1` = Ghost job warning (> 180 days)<br>`2` = Execution error |

### Invocation Examples
Call via `run_script` or command line:
```bash
# Direct parameters
python3 scripts/coach_strike.py --title "Principal Cloud Architect" --company "Global Retailer" --rate 1100 --age-days 35

# From JSON payload
python3 scripts/coach_strike.py --json /path/to/mandate.json
```

---

## Examples

### Example 1: Acute Desperation Mandate Evaluation
**Input Command**:
```bash
python3 scripts/coach_strike.py --title "Lead GenAI Architect" --company "Fintech Corp" --rate 1000 --age-days 45
```
**JSON Output**:
```json
{
  "status": "success",
  "leverage": {
    "urgency_tier": "acute_desperation",
    "urgency_badge": "Acute Desperation (Unfilled 30-90d)",
    "rate_headroom_pct": 25.0,
    "suggested_bid_eur": 1250.0,
    "is_ghost_risk": false,
    "leverage_score": 88
  },
  "strike_pack": {
    "inmail_hook": "Noticed your team is scaling Lead GenAI Architect initiatives at Fintech Corp. We recently unblocked a parallel enterprise architectural transition, achieving production stability in 30 days.",
    "b2b_proposal": "We engage as an interim Principal Technical Advisor to audit architectural bottlenecks, stabilize core delivery pipelines, and institute repeatable engineering standards at Fintech Corp within 60 days.",
    "commercial_terms": {
      "day_rate_eur": 1250.0,
      "monthly_billing_eur": 25000.0,
      "six_month_value_eur": 137500.0,
      "contract_modality": "B2B Commercial Consulting (Outside IR35 / Commercial Invoicing)",
      "billing_cycle": "Bi-weekly sprint billing on 10-day cycles"
    },
    "attack_questions": [
      "How are you currently isolating deployment backpressure across Lead GenAI Architect delivery squads?",
      "What is your target recovery time objective (RTO) during unexpected integration outages?",
      "How is cross-functional technical debt prioritized against quarterly regulatory commitments?"
    ],
    "economic_buyer": {
      "department": "AI Architecture & Engineering",
      "suggested_titles": [
        "VP of Engineering",
        "Chief Data Officer",
        "Head of AI Platform"
      ],
      "linkedin_xray": "site:linkedin.com/in (\"VP of Engineering\" OR \"Chief Data Officer\" OR \"Head of AI\") \"Fintech Corp\"",
      "rationale": "Engineering heads own delivery velocity and model latency SLAs, needing veteran execution capacity."
    }
  }
}
```
**Exit Code**: `0`

---

## Limitations

- **Stale Market Postings**: Listings older than 180 days frequently represent unmanaged evergreen job slots; always confirm budget availability prior to commitment.
- **Intermediary Fee Variance**: Staffing agencies apply margins between 15% and 30%; ensure day rates are stated as net contractor pay.
- **Cross-Border Tax Treaties**: Outside IR35 and Swiss commercial invoicing require formal company registration and independent business insurance.

---

## Troubleshooting

| Symptom / Error | Root Cause | Remediation |
| :--- | :--- | :--- |
| Exit code `1` with Ghost Job flag | Mandate posting is older than 180 days | Verify company still has open headcount or check fresh ATS listings before dispatching outreach. |
| Rate headroom calculated as 0% | Stale listing or low urgency tier | Position value proposition on strategic risk remediation rather than rate discounting. |
| Exit code `2` with runtime error | Malformed arguments or missing JSON file | Provide required arguments (`--title`, `--rate`) or verify JSON file path. |
| Buyer target defaults to general CTO | Unrecognized domain keywords in job title | Include standard domain terms (`audit`, `security`, `ai`, `cloud`) in title or description. |
