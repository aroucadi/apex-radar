# Apex Radar ⚡

> Autonomous intelligence engine that discovers, gates, scores, and generates bespoke executive strike packs for high-ticket remote contracts and fractional mandates (€700–€2,000/day | $10k–$30k/month).

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Tests: 134 Passed](https://img.shields.io/badge/Tests-134%20Passed-brightgreen.svg)](tests/)
[![Python: 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Framework-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![Architecture: SQLite%20%2F%20Firestore](https://img.shields.io/badge/Storage-SQLite%20%7C%20Firestore-orange.svg)](src/storage/)

---

## 🎬 Terminal Demo

```
┌────────────────────────────────────────────────────────────────────────────────┐
│  APEX RADAR // HIGH-TICKET CONTRACT INTELLIGENCE                               │
│  [1] INGESTION  -> 14 ATS Feeds (Greenhouse, Lever, Ashby) + 5 Regional APIs  │
│  [2] GATER      -> Filtered 84 roles (dropped permanent, equity-only, low-pay) │
│  [3] SCORER     -> 12 Tier-A matches identified (Fit Score >= 85, Rate >= €900)│
│  [4] STRIKE     -> 4-Part Executive Proposal & Tailored InMail Hook Generated  │
└────────────────────────────────────────────────────────────────────────────────┘
```
*(Reproducible terminal recording script available in [assets/demo.tape](assets/demo.tape) via Charm VHS).*

---

## ⚡ 60-Second Install

Get Apex Radar running locally with a single copy-paste command:

### Option A: Local Python Environment
```bash
git clone https://github.com/apex-radar/apex-radar.git && cd apex-radar && pip install -r requirements.txt && py -m src.cli serve --port 8080
```
Open [http://localhost:8080](http://localhost:8080) to access the interactive Cockpit.

### Option B: Docker Container
```bash
docker run -d -p 8080:8080 -e STORAGE_BACKEND=sqlite ghcr.io/apex-radar/apex-radar:latest
```

---

## 🤖 Universal Multi-Harness Compatibility

Apex Radar conforms to the **Open Agent Skills Standard** and integrates seamlessly into autonomous AI agent workflows across major coding harnesses:

| Harness | Primary Invocation | Agent Capability |
| :--- | :--- | :--- |
| **Google Antigravity** | `py -m src.cli scan` / API `/api/leads` | Automated background scanning, Telegram alerts, and candidate profile matching. |
| **Claude Code** | `claude -p "py -m src.cli probe --url <url>"` | On-demand mandate extraction, rate analysis, and strike pack drafting. |
| **Cursor / Windsurf** | Command Palette / Terminal Tool | In-editor mandate evaluation against active workspace profile. |
| **Gemini CLI** | `gemini-api` + CLI wrapper | Multi-lingual contract normalization and Gemini-powered role evaluation. |

---

## 🎯 What Makes Apex Radar Different

Unlike generic job scrapers that monitor low-yield permanent employment, Apex Radar is purpose-built for senior contractors, technical delivery leads, fractional executives, and specialized consultants:

### 1. Direct Public ATS Ingestion (Zero Scraping Fragility)
Connects directly to unblocked, public JSON board APIs of modern enterprise tech companies:
- **Greenhouse API**: (`boards-api.greenhouse.io/v1/boards/{token}/jobs`)
- **Lever API**: (`api.lever.co/v0/postings/{token}`)
- **Ashby API**: (`api.ashbyhq.com/posting-api/job-board/{token}`)
- **Regional Feeds**: `SwissDevJobs`, `Adzuna API` (16 countries), `Jobicy`, `RemoteOK`, `Free-Work IT Freelance`.

### 2. DOM-Free Universal Content Reducer & Extractor
Extracts structured contract metadata from unconfigured arbitrary URLs without fragile DOM selectors:
- Strips `<script>`, `<style>`, `<svg>`, `<nav>`, and tracking pixels, reducing raw HTML byte size by 85%.
- Uses Gemini Structured Output with regex fallbacks to parse daily rates, IR35 status, currency divisors, and remote scope.

### 3. Profile-Agnostic Dynamic Matching
Matches opportunities against user candidate profiles across 6 weighted dimensions (Rate Yield, Geographic Fit, Role Alignment, Remote Flexibility, Strategic Skills, Recency):
- **Built-in Archetypes**: AI Delivery Director, Fractional CISO, SOX Audit Lead.
- **Custom Upload**: Upload your CV (PDF or plaintext) via `/api/profile/upload-text` to calibrate your unique scoring weights and outreach hooks.

### 4. Instant URL Strike Probe (<kbd>P</kbd>)
Found an interesting mandate on LinkedIn, a company board, or Twitter?
- Press <kbd>P</kbd> in the Web Cockpit or run `py -m src.cli probe --url <url>` to extract rates, compute fit score, and generate a 4-part executive proposal (Value Hook, Strategic Levers, Commercial Model, Attack Questions) in under 2 seconds.

---

## ⌨️ CLI Quick Reference

```bash
# Ingest and scan across all regional feeds & ATS boards (dry run)
py -m src.cli scan --dry-run

# Display portfolio telemetry & yield distribution
py -m src.cli stats

# Filter and list top Tier-A opportunities (>= 700 EUR/day)
py -m src.cli list --high-yield

# Probe an unconfigured URL or raw mandate description
py -m src.cli probe --url "https://boards.greenhouse.io/company/jobs/12345"

# Launch local dashboard server
py -m src.cli serve --port 8080
```

---

## 🧪 Automated Test Suite

Comprehensive test coverage across connectors, deduplication, normalizers, evaluators, and UI endpoints:

```bash
# Run 134 automated unit & integration tests
py -m pytest

# Run dead-code static analysis
ruff check src tests scripts --select F401,F841,B007
```

```
============================ 134 passed in 39.15s =============================
```

---

## 📁 Repository Architecture

```
apex-radar/
├── src/
│   ├── alerts/          # Telegram & multi-channel alert dispatchers
│   ├── connectors/      # Direct ATS (Greenhouse, Lever, Ashby) & Regional APIs
│   ├── evaluator/       # Dynamic candidate scoring & 4-part strike pack generation
│   ├── models/          # Pydantic v2 schemas for leads, compensation, & telemetry
│   ├── pipeline/        # Ingestion, deduplication, content reduction, & rate normalizer
│   ├── scout/           # Dork synthesizer & ATS portal fingerprinter
│   ├── storage/         # Dual backend: local SQLite (WAL mode) & Cloud Firestore
│   └── ui/              # FastAPI server, Jinja2 templates, & Tailwind dashboard
├── tests/               # 134 hermetic unit & integration tests
├── assets/              # Terminal demo scripts & media assets
├── CONTRIBUTING.md      # Contribution guidelines & PR hygiene standards
├── LICENSE              # MIT Permissive Open-Source License
└── requirements.txt     # Locked production dependencies
```

---

## 📄 License & Community

Apex Radar is open-source software licensed under the [MIT License](LICENSE). Contributions, bug reports, and new ATS connectors are welcome — please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR.
