# Remote AI Contract Radar ⚡

> **High-Ticket Remote AI Contract & Freelance Opportunity Engine for Europe, MENA & Global Tech**  
> Tailored specifically for **Alaa Eddine Roucadi** (Technical Delivery Lead & Senior Agile Coach | AI-Augmented SDLC & Scaled Delivery).

---

## 🚀 Overview & Purpose

The **Remote AI Contract Radar** is an automated intelligence pipeline engineered to discover, filter, semantically score, and alert on high-paying **100% remote freelance / B2B contract** opportunities.

Unlike macro employment trackers that monitor generic permanent jobs, this engine is strictly designed for **high-ticket independent consulting mandates (€800–€1400/day | $8k–$18k/month)** across:
1. **Europe & UK (Priority Rank 1)**: UK day-rate contract hubs (JobServe), French tech freelance (Free-Work), and European project platforms (Freelancermap).
2. **GCC & MENA (Priority Rank 2)**: UAE, Saudi Arabia (Vision 2030 tech initiatives), and regional remote advisory contracts (Bayt, GulfTalent).
3. **Global 100% Remote (Priority Rank 3)**: Worldwide remote engineering platforms (Jobicy, Remotive, Himalayas, Y Combinator).

---

## 💡 What We Learned & Upgraded from the DACH Tracker

| Dimension | Macro DACH Tracker | Remote AI Contract Radar (Our Engine) |
| :--- | :--- | :--- |
| **Contract Strictness** | Lumped all jobs together; $>90\%$ were permanent employment (CDI / Festanstellung). | **Strict Contract Gate**: Isolates B2B, freelance, daily rate (TJM), interim, and fractional mandates. |
| **Remote Policy** | Ignored remote flags; jobs in multiple cities were duplicated. | **Strict Remote Gate**: Verifies 100% remote eligibility (Global Remote, EMEA $\pm 2$h, Europe-wide). Rejects rigid on-site or mandatory relocation. |
| **Description Depth** | Truncated 99.6% of descriptions to 450 characters (missed contractual clauses). | **Full-Text Ingestion**: Complete job descriptions captured to evaluate TJM, tech stack, and contract terms. |
| **Evaluation Model** | 71-term static regex dictionary (counted keywords like "Python"). | **Semantic LLM Evaluator (Gemini Flash)**: Evaluates full scope against Alaa's specific CV (MCP, Jira agentic workflows, LeSS/SAFe in banking) and drafts **custom 2-sentence executive outreach hooks**. |
| **Commercial Prioritization**| No day-rate normalization or commercial tiering. | **Visual High-Yield Prioritization**: Standardizes multi-currency rates into EUR daily rate and flags **$\ge €700$/day** as high-yield targets. |
| **Action Delivery** | Passive static web dashboard. | **Proactive Instant Push**: Pushes **Tier-A leads ($\ge 85\%$ fit)** directly to a private **Telegram channel/bot** within minutes. |

---

## 🛠️ Architecture

```
[Connectors: Europe/UK (Rank 1), GCC/MENA (Rank 2), Global Tech (Rank 3)]
                               │
                               ▼
                      [Raw Lead Ingestion]
                               │
                               ▼
                  [Hard Gating: Remote & Contract]
                               │
                               ▼
                    [SHA-256 Deduplication]
                               │
                               ▼
                   [Compensation Normalizer]
                 (EUR Daily Rate Equivalent)
                               │
                               ▼
               [Semantic Evaluator: Gemini / Fallback]
          (Score 0-100, Tier A/B/C, 2-Sentence Pitch Hook)
                               │
                     ┌─────────┴─────────┐
                     ▼                   ▼
             [Tier-A Leads]      [All Leads: Tier A/B/C]
                     │                   │
                     ▼                   ▼
           [Telegram Alert Bot]   [SQLite Store & Web Radar UI]
```

---

## ⚡ Quickstart Guide

### 1. Requirements & Setup
```bash
# Clone and enter the repository
cd D:\rouca\DVM\workPlace\remote-ai-contract-radar

# Configure your environment
cp .env.example .env
# Edit .env with your Telegram bot token, chat ID, and Gemini API key (optional)
```

### 2. Run Radar Scan (CLI)
```bash
# Run a dry-run scan (simulates Telegram alert without sending)
py src/cli.py scan --dry-run

# Run full live scan across all regions
py src/cli.py scan

# Filter scan specifically to Europe & UK (Priority 1)
py src/cli.py scan --region europe_uk
```

### 3. Browse Scored Contracts in Terminal
```bash
# List top scored contract leads
py src/cli.py list

# Filter only High-Yield contracts (≥ €700/day)
py src/cli.py list --high-yield

# View full opportunity dossier and pre-drafted pitch hook
py src/cli.py show <posting_id>

# View pipeline telemetry & stats
py src/cli.py stats
```

### 4. Test Telegram Connectivity
```bash
# Send a test alert to your Telegram channel
py src/cli.py test-alert
```

### 5. Launch the Web Radar Dashboard
```bash
# Start local dashboard at http://127.0.0.1:8000
py src/cli.py serve
```
Open your browser at **`http://127.0.0.1:8000`** to view the dark-mode Obsidian/Phosphor interactive radar with instant filtering, search, rate badges, and one-click pitch copy buttons.

---

## 🧪 Testing Suite

Run the complete test suite:
```bash
py -m pytest tests/ -v
```
Includes 24+ automated tests covering:
- Ingestion connectors & XML/JSON parsers
- Strict Contract Gate & Remote Gate
- Compensation & Day-Rate normalizer
- SHA-256 deduplication & staleness detection
- Semantic scoring & rule-based fallback
- End-to-end pipeline sync
- Telegram alert dispatching
- FastAPI web endpoints

---

## ⚖️ License
MIT License. Built for independent contractor intelligence.
