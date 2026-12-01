---
name: apex-radar
description: Use when sourcing, vetting, and pitching B2B remote contracts (€700–€2,000/day). Ingests ATS boards and drafts strike packs.
allowed-tools: "Bash(python3:*) Read"
metadata:
  author: "Alaa Roucadi <aroucadi@gmail.com>"
  version: "1.0.0"
  tags:
    - "contracts"
    - "ats-ingestion"
    - "b2b-mandates"
    - "executive-proposals"
    - "remote-work"
---

# Apex Radar — Contract & Mandate Intelligence Skill

Operate as an **Executive Mandate Reconnaissance Specialist and Principal Technical Consultant**. Discover, evaluate, gate, and synthesize high-converting proposals for elite B2B contract opportunities (€700–€2,000+/day | $10k–$30k/month).

---

## Purpose

Use this skill when you need to:
- Identify high-yield B2B contract and freelance mandates from structured ATS endpoints or unstructured job postings.
- Filter out low-yield, junior, or permanent employee roles deterministically before consuming model reasoning tokens.
- Score qualified mandates against a candidate profile across rate yield, architectural seniority, domain skills, and remote flexibility.
- Synthesize ready-to-send 4-part executive strike proposals tailored to the client's immediate operational bottlenecks.

---

## Prerequisites

- **Python Runtime**: Python 3.10+ installed and available on `PATH`.
- **Dependencies**: Zero external pip dependencies required for deterministic gating (`verify_opportunity.py` uses the standard library).
- **Tool Access**: Shell execution (`bash`) and file read (`file_read`) capabilities to run verification scripts and read mandate payloads.

---

## Instructions

Execute the following 4 phases sequentially when scanning, probing, or drafting proposals:

1. **Ingest and Normalize Opportunity Surface**:
   - Query direct public ATS API endpoints without browser scraping:
     - Greenhouse: `boards-api.greenhouse.io/v1/boards/{token}/jobs`
     - Lever: `api.lever.co/v0/postings/{token}`
     - Ashby: `api.ashbyhq.com/posting-api/job-board/{token}`
   - Strip navigational chrome, scripts, and styling tags using DOM-free content reduction when evaluating unconfigured direct URLs.

2. **Execute Deterministic B2B Gating**:
   - Run `run_script` with `scripts/verify_opportunity.py` on the raw mandate text before performing LLM evaluation:
     ```bash
     python3 scripts/verify_opportunity.py --text "<mandate_content>"
     ```
   - Reject junior, trainee, student, and apprenticeship keywords (`ausbildung`, `praktikum`, `werkstudent`, `internship`, `trainee`).
   - Validate presence of B2B contract indicators (`contract`, `freelance`, `b2b`, `fractional`, `tjm`, `tagessatz`, `outside ir35`).
   - Verify rate meets minimum threshold ($\ge €700/\text{day}$ or $\ge €120,000/\text{year}$).

3. **Score Multi-Factor Fit Matrix**:
   - Calculate composite fit score ($0\text{–}100$) across 6 weighted dimensions:
     - **Rate Yield (25%)**: Proximity to target rate corridor (€1,000–€1,600/day).
     - **Role Alignment (25%)**: Principal, Staff, or Lead architectural ownership.
     - **Core Competencies (20%)**: Technical stack and domain overlap.
     - **Geographic Fit (15%)**: Alignment with target hubs (Switzerland, UK, EU, GCC, US).
     - **Remote Flexibility (10%)**: 100% remote vs. manageable hybrid.
     - **Recency (5%)**: Freshness penalty for postings older than 14 days.

4. **Synthesize 4-Part Strike Pack**:
   - Generate ready-to-send proposal materials for Tier-A leads (Fit Score $\ge 85$):
     - **InMail Hook**: A 2-sentence direct hook addressing the hiring leader's core operational pain point.
     - **B2B Proposal**: Executive value proposition, delivery milestones, and relevant client track record.
     - **Commercial Model**: Day rate framing and tax governance clarity (e.g. Outside IR35, Swiss commercial invoice).
     - **Attack Questions**: 3 high-signal technical questions demonstrating immediate operational authority.

---

## Scripts & Tooling

Documented scripts included in this skill:

| Script | Purpose | Usage / Arguments | Exit Codes |
| :--- | :--- | :--- | :--- |
| `scripts/verify_opportunity.py` | Deterministic validator for contract leads and daily rates | `python3 scripts/verify_opportunity.py [--text '<content>' \| <file_path>]` | `0` = Qualified mandate ($\ge €700/\text{day}$)<br>`1` = Disqualified (junior or low-yield)<br>`2` = Argument or runtime error |

### Invocation Examples
Call via `run_script` or command line:
```bash
# Verify raw text
python3 scripts/verify_opportunity.py --text "Senior AI Architect. €1200/day. Remote B2B mandate."

# Verify saved file
python3 scripts/verify_opportunity.py /path/to/lead_posting.json
```

---

## Examples

### Example 1: Deterministic Verification
**Input Command**:
```bash
python3 scripts/verify_opportunity.py --text "Principal Platform Engineer. Contract Outside IR35. £850/day. Remote UK/EU."
```
**JSON Output**:
```json
{
  "passed": true,
  "is_contract": true,
  "extracted_daily_rate": 850.0,
  "rejection_reasons": []
}
```
**Exit Code**: `0` (Qualified)

### Example 2: 4-Part Strike Pack Output
```markdown
### 1. InMail Hook
Noticed your team is scaling multi-region ATS ingestion while dealing with rate-limiting bottlenecks. We recently stabilized a similar pipeline processing 50k events/sec with sub-second fanout.

### 2. B2B Proposal
We step in as an interim Lead Architect to deliver zero-downtime queue restructuring, enforce schema validation across external ingestors, and unblock your engineering release cycle within 4 weeks.

### 3. Commercial Model
- Engagement: B2B Commercial Contract (Outside IR35 / B2B Commercial Invoicing)
- Rate: €1,250/day on 10-day bi-weekly sprint billing

### 4. Attack Questions
1. How are you currently handling backpressure during peak ATS webhook bursts?
2. What is your deduplication TTL for cross-posted candidate profiles?
3. Is your downstream data warehouse indexed for concurrent analytical querying?
```

---

## Limitations

- **Currency Parsing**: Recognizes standard ISO symbols (`€`, `EUR`, `CHF`, `£`, `GBP`, `$`, `USD`, `AED`). Unrecognized local currencies require pre-normalization.
- **Anti-Bot Gated Portals**: Does not bypass CAPTCHAs or Cloudflare challenge pages on unconfigured private boards. Ingest via direct ATS JSON endpoints or provide normalized text.
- **Rate Normalization**: Annual salaries are normalized assuming a 220-day consulting year when calculating daily rate equivalency.

---

## Troubleshooting

| Symptom / Error | Root Cause | Remediation |
| :--- | :--- | :--- |
| Exit code `1` with rejection reason | Posting contains junior keyword (`intern`, `werkstudent`, `trainee`) or rate $< €700/\text{day}$ | Verify opportunity meets minimum B2B criteria; discard or renegotiate rate. |
| Exit code `2` with usage error | Target file path does not exist or `--text` flag is missing content | Provide valid file path or pass text enclosed in quotes: `--text "<content>"`. |
| Rate not detected | Currency symbol or day denominator is separated by unsupported formatting | Ensure rate text follows standard notation (e.g. `€1200/day` or `£850 per day`). |
