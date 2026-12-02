---
name: domain-tools
description: Use when querying enterprise ATS job boards, synthesizing candidate search dorks, or gating B2B contracts.
allowed-tools: "Bash(python3:*) Read"
metadata:
  author: "Apex Radar Team <support@example.com>"
  version: "1.0.0"
  tags:
    - "ats-connectors"
    - "search-dorks"
    - "rate-verifier"
    - "market-gater"
    - "b2b-intelligence"
---

# Domain Tools — Reconnaissance, Ingestion, Gating & Dork Synthesis Skill

Operate as an **Automated Reconnaissance & Mandate Gating Engineer**. Ingest unblocked enterprise job feeds from public ATS platforms, generate high-precision search dorks, filter out low-yield or junior listings, and verify daily rates against high-yield consulting corridors (€700–€2,000/day).

---

## Purpose

Use this skill when you need to:
- Query direct public JSON endpoints for Greenhouse, Lever, and Ashby without DOM scraping or browser automation.
- Synthesize candidate-specific search dorks across ATS direct, enterprise B2B, and retained advisory categories.
- Filter out junior, student, internship, and speculative talent pool postings deterministically.
- Detect recruitment agencies and intermediaries to adjust commercial margins.
- Verify that mandate compensation meets minimum consulting thresholds ($\ge €700/\text{day}$).

---

## Prerequisites

- **Python Runtime**: Python 3.10+ installed and available on `PATH`.
- **Dependencies**: Zero external dependencies. All scripts use standard library modules (`argparse`, `json`, `re`, `sys`, `pathlib`).
- **Tool Access**: Shell execution (`bash`) and file reading (`read_file`) capabilities.

---

## Instructions

Execute the following 4 phases sequentially when discovering, ingesting, or gating contract mandates:

1. **Ingest Direct ATS Feed**:
   - Query direct public JSON API endpoints for target enterprise employers:
     - Greenhouse: `boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true`
     - Lever: `api.lever.co/v0/postings/{slug}?mode=json`
     - Ashby: `api.ashbyhq.com/posting-api/job-board/{slug}`
   - Ingest clean title, company, location, and job description without DOM scraping or browser rendering.

2. **Synthesize Targeted Search Dorks**:
   - Execute `run_script` with `scripts/synthesize_dorks.py` to generate candidate-specific search strings:
     ```bash
     python3 scripts/synthesize_dorks.py --role "<role>" --country "<country>" --skills "<skill1,skill2>"
     ```
   - Review output dorks across three complementary categories:
     - `ats_direct`: Pinpoint postings hosted directly on `boards.greenhouse.io`, `jobs.lever.co`, and `jobs.ashbyhq.com`.
     - `enterprise_b2b`: Corporate career portals filtered with strict negative exclusions (`-intern -junior -trainee`).
     - `advisory_retained`: Fractional leadership and retained consulting mandates.

3. **Execute Deterministic Market Gating**:
   - Execute `run_script` with `scripts/verify_opportunity.py` on raw mandate text:
     ```bash
     python3 scripts/verify_opportunity.py --text "<mandate_text>"
     ```
   - Check rejection filters:
     - Multi-lingual junior exclusions (`ausbildung`, `praktikum`, `werkstudent`, `internship`, `trainee`).
     - Speculative talent pool exclusions (`initiativbewerbung`, `talentpool`, `spontaneous application`).
     - Non-contract or permanent-only indicators.

4. **Verify Rate Corridors & Intermediary Flags**:
   - Verify extracted day rate meets threshold ($\ge €700/\text{day}$ or $\ge €120,000/\text{year}$).
   - If day rate is missing or sub-floor, propose commercial rate negotiation or reclassification to milestone advisory.
   - Detect staffing agency presence (`hays`, `michael page`, `randstad`, `gulp`, `solcom`) and activate intermediary margin shield.

---

## Scripts & Tooling

| Script | Purpose | Usage / Arguments | Exit Codes |
| :--- | :--- | :--- | :--- |
| `scripts/verify_opportunity.py` | Deterministic validator for contract leads and daily rates | `python3 scripts/verify_opportunity.py [--text '<content>' \| <file_path>]` | `0` = Qualified mandate ($\ge €700/\text{day}$)<br>`1` = Disqualified (junior or low-yield)<br>`2` = Argument or runtime error |
| `scripts/synthesize_dorks.py` | Generates candidate-specific Google & ATS search dorks | `python3 scripts/synthesize_dorks.py [--role '<role>'] [--country '<country>'] [--skills '<skills>'] [--limit <n>]` | `0` = Dorks generated successfully<br>`2` = Argument or execution error |

### Invocation Examples
Call via `run_script` or command line:
```bash
# Verify raw text
python3 scripts/verify_opportunity.py --text "Principal Cloud Architect. Contract Outside IR35. £950/day. 100% Remote."

# Synthesize dorks
python3 scripts/synthesize_dorks.py --role "Lead AI Architect" --country "switzerland" --skills "GenAI,LLMOps,Python"
```

---

## Examples

### Example 1: Deterministic Mandate Verification
**Input Command**:
```bash
python3 scripts/verify_opportunity.py --text "Senior Security Consultant. Freelance B2B mandate. €1100/day. Remote EU."
```
**JSON Output**:
```json
{
  "passed": true,
  "is_contract": true,
  "extracted_daily_rate": 1100.0,
  "is_agency": false,
  "agency_name": null,
  "rejection_reasons": []
}
```
**Exit Code**: `0`

### Example 2: Search Dork Synthesis
**Input Command**:
```bash
python3 scripts/synthesize_dorks.py --role "Lead Cloud Architect" --country "europe_uk" --skills "Kubernetes,AWS,Terraform"
```
**JSON Output**:
```json
{
  "status": "success",
  "count": 3,
  "dorks": [
    {
      "category": "ats_direct",
      "country": "europe_uk",
      "query": "(site:jobs.lever.co OR site:boards.greenhouse.io OR site:jobs.ashbyhq.com OR site:apply.workable.com) (\"contract\" OR \"outside ir35\" OR \"freelance\" OR \"day rate\") \"Lead Cloud Architect\" \"europe_uk\"",
      "description": "Direct ATS job board search for Lead Cloud Architect contracts in europe_uk"
    }
  ]
}
```
**Exit Code**: `0`

---

## Limitations

- **Currency Conversion Parity**: Rate parsing identifies standard currency symbols (`€`, `CHF`, `£`, `$`, `AED`). Extreme exchange rate swings require periodic corridor updates.
- **Private ATS Portals**: Does not bypass CAPTCHAs or Cloudflare challenge gates on gated private intranets; use direct public JSON endpoints instead.
- **Unstructured Rate Ranges**: When postings display wide compensation ranges (e.g. €600–€1000/day), the script validates the midpoint or ceiling before triggering disqualification.

---

## Troubleshooting

| Symptom / Error | Root Cause | Remediation |
| :--- | :--- | :--- |
| Exit code `1` with rejection reason | Posting contains junior keyword or rate $< €700/\text{day}$ | Discard junior posting or renegotiate compensation to meet professional consulting standards. |
| Exit code `2` with usage error | Target file path does not exist or `--text` flag is empty | Provide valid file path or pass text enclosed in quotes: `--text "<content>"`. |
| Zero search dorks returned | Unsupported country code or empty skill list | Default to `global` country code and supply standard technical competencies. |
| Agency detected when direct client expected | Job description references third-party staffing partner | Route lead through agency margin shield cadence instead of direct executive sponsor outreach. |
