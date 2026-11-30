# Apex Radar ⚡

> **Tired of sifting through thousands of lowball job listings?**  
> **Apex Radar** is an autonomous, self-hosted engine that pulls high-paying contracts & executive mandates (€700–€2,000/day | $10k–$30k/month) directly from enterprise ATS endpoints (Greenhouse, Lever, Ashby), matches them against your resume, and generates ready-to-send executive proposals in seconds.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Tests: 134 Passed](https://img.shields.io/badge/Tests-134%20Passed-brightgreen.svg)](tests/)
[![Python: 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Framework-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![Local-First](https://img.shields.io/badge/Privacy-100%25%20Local%20SQLite-orange.svg)](src/storage/)

---

## ⚡ 30-Second Quickstart

You don't need to configure cloud accounts or set up databases. Launch in one command:

### 1. One-Line Installers
```bash
# macOS & Linux
curl -fsSL https://raw.githubusercontent.com/aroucadi/apex-radar/main/install.sh | bash

# Windows PowerShell
iwr -useb https://raw.githubusercontent.com/aroucadi/apex-radar/main/install.ps1 | iex
```

### 2. Manual Clone & Launch
```bash
git clone https://github.com/aroucadi/apex-radar.git && cd apex-radar && python quickstart.py
```

`quickstart.py` will automatically install dependencies, initialize your local database, seed demo mandates, and open the Cockpit at **http://localhost:8080** in your browser.

*Prefer Docker?*
```bash
docker run -d -p 8080:8080 -e STORAGE_BACKEND=sqlite ghcr.io/aroucadi/apex-radar:latest
```

---

## 💡 How It Works

```mermaid
flowchart LR
    A["📄 Your Resume / Profile<br/>(PDF or Text)"] --> D["🧠 Matcher & Dynamic Scorer"]
    B["🌐 14 Enterprise ATS Feeds<br/>(Greenhouse, Lever, Ashby)"] --> C["🛡️ B2B Gater<br/>(Drops junior & low-pay)"]
    C --> D
    D --> E["📊 Interactive Web Cockpit<br/>(Sorted by Fit Score & Day Rate)"]
    E --> F["⚡ 4-Part Strike Proposal<br/>(Hooks, Levers, Rate Terms, Questions)"]
```

---

## 🚀 3 Ways to Use Apex Radar

### 1. The Interactive Web Cockpit (No CLI Needed)
1. Open **`http://localhost:8080`**.
2. **Select your profile**: Pick a pre-set archetype (*AI Delivery Director, Fractional CISO, SOX Audit Lead*) or upload your own CV.
3. **Filter high-yield mandates**: View opportunities sorted by daily rate (€/day, CHF/day, £/day) and Fit Score (0–100).
4. **Click "⚡ Fire & Track Deal"**: Instantly generates a customized outreach pitch pack:
   - **InMail Hook**: A punchy 2-sentence direct message to the hiring director.
   - **B2B Proposal**: Executive framing tailored to the client's domain.
   - **Commercial Terms**: Suggested day rates & delivery models (Outside IR35, Swiss mandate, etc.).
   - **Attack Questions**: 3 technical questions to prove senior authority in interviews.

### 2. The Instant URL Strike Probe (<kbd>P</kbd>)
Found an interesting job posting on LinkedIn, Twitter, or an external company site?
1. Press **<kbd>P</kbd>** anywhere in the Web Cockpit (or run `apex probe --url <url>`).
2. Paste the URL or raw job description.
3. In under 2 seconds, Apex Radar:
   - Cleans the page (strips 85% of HTML bloat).
   - Extracts daily compensation & IR35/contract status.
   - Computes your match score and drafts a tailor-made proposal.

### 3. The Command Line / Agent Workflow
For developers and autonomous AI agents:
```bash
# Ingest and scan across all regional feeds & ATS endpoints
apex scan --dry-run

# Show portfolio metrics & yield distribution
apex stats

# Filter Tier-A opportunities (>= €700/day)
apex list --high-yield

# Probe an unconfigured URL
apex probe --url "https://boards.greenhouse.io/gitlab/jobs/12345"

# Run background monitoring daemon
apex schedule --interval 4
```

---

## 🎯 What Makes Apex Radar Different?

| Problem with Macro Job Boards | How Apex Radar Solves It |
| :--- | :--- |
| **Recruiter Spam & Reposts** | Pulls **directly** from enterprise public ATS JSON endpoints (`boards-api.greenhouse.io`, `api.lever.co`, `api.ashbyhq.com`), bypassing scrapers and middlemen. |
| **Hidden Compensation** | Automatically detects and normalizes currencies (€, CHF, £, $, AED), converting yearly salaries, hourly rates, and contractor TJMs to a standardized daily rate. |
| **Fragile Web Scrapers** | Uses **DOM-free content reduction**: strips HTML tags, scripts, and navbars, condensing pages by 85% before structured extraction. |
| **Generic Applications** | Automatically generates high-converting, 4-part executive proposals tailored to the specific role and company pain points. |
| **Cloud/Privacy Lock-in** | **100% local-first**: your resume and lead history stay in a local SQLite database (`data/radar.db`) on your machine. |

---

## 🤖 Universal Multi-Harness Agent Compatibility

Apex Radar conforms to the **Open Agent Skills Standard** and integrates natively into autonomous AI agent workflows:

| Harness | How to Invoke | Capability |
| :--- | :--- | :--- |
| **Google Antigravity** | `py -m src.cli scan` / API `/api/leads` | Automated background scanning, Telegram alerts, and candidate profile matching. |
| **Claude Code** | `claude -p "apex probe --url <url>"` | On-demand mandate extraction, rate analysis, and strike pack drafting. |
| **Cursor / Windsurf** | Integrated Terminal / Tool | In-editor mandate evaluation against active workspace profile. |
| **Gemini CLI** | `gemini-api` + CLI wrapper | Multi-lingual contract normalization and Gemini-powered role evaluation. |

---

## ❓ Frequently Asked Questions (FAQ)

<details>
<summary><b>Is this tool only for AI jobs?</b></summary>

**No.** While the engine was originally inspired by AI engineering mandates, it classifies and scores roles across **all technical and leadership professions**:
- Software Engineering (Backend, Frontend, Fullstack, Cloud, Python, Java, Go, Rust)
- DevOps, Platform & Kubernetes
- Cybersecurity, SecOps & Fractional CISO
- Technical Delivery, Agile Coaching & Program Management
- Finance, IT Audit & SOX Compliance
- AI, Machine Learning & Data Engineering
</details>

<details>
<summary><b>Is this tool only for 100% remote jobs?</b></summary>

**No.** By default, Apex Radar tracks **Remote**, **Hybrid** (e.g., 1–2 days/month in Zurich, London, Frankfurt, or Paris), and **Onsite** mandates. You can toggle strict remote-only mode if you only want 100% work-from-anywhere roles.
</details>

<details>
<summary><b>Is this tool only for freelance contracts, or also permanent jobs?</b></summary>

**Both.** While it specializes in high-yield B2B day-rate contracts (€700–€2,000/day, Outside IR35, TJM), it also ingests and tracks permanent leadership and principal roles. You can filter by contract type anytime in the UI.
</details>

<details>
<summary><b>Do I need an OpenAI or Gemini API key to run it?</b></summary>

**No.** Apex Radar includes a built-in heuristic and regex engine that normalizes rates, parses contracts, and filters noise **100% offline with zero API keys required**. Adding a `GEMINI_API_KEY` in your `.env` is optional for enhanced AI structured extraction and deeper proposal synthesis.
</details>

<details>
<summary><b>Is my resume and personal data private?</b></summary>

**Yes, 100%.** Apex Radar runs locally on your machine. All data is persisted in a local SQLite file (`data/radar.db`). Nothing is shared, uploaded, or transmitted to any third-party server.
</details>

---

## 🧪 Testing & Code Hygiene

Apex Radar is engineered to senior open-source reliability standards:
- **134 Automated Tests Passing** in under 40s (`py -m pytest`)
- **Zero Dead Code** (`ruff check src tests scripts --select F401,F841,B007`)
- **Hermetic Unit Tests**: No blocking live network calls during tests.

```bash
# Run test suite
py -m pytest

# Run linting
ruff check src tests scripts --select F401,F841,B007
```

---

## 📁 Repository Structure

```
apex-radar/
├── quickstart.py        # 1-click zero-config local setup & launch script
├── pyproject.toml       # Modern packaging standard with 'apex' CLI entrypoint
├── requirements.txt     # Production dependencies
├── Dockerfile           # Local & cloud container configuration
├── src/
│   ├── alerts/          # Telegram & notification dispatchers
│   ├── connectors/      # Direct ATS (Greenhouse, Lever, Ashby) & regional APIs
│   ├── evaluator/       # Dynamic candidate matching & 4-part pitch pack generator
│   ├── models/          # Pydantic v2 domain schemas (leads, rates, profiles)
│   ├── pipeline/        # DOM-free reducer, deduplicator, gater, & rate normalizer
│   ├── scout/           # Candidate-driven dork synthesizer & ATS fingerprinter
│   ├── storage/         # Dual backend: Local SQLite (WAL) & Cloud Firestore
│   └── ui/              # FastAPI server, Jinja2 templates, & Tailwind dashboard
├── tests/               # 134 automated unit & integration tests
├── assets/              # Terminal demo scripts (demo.tape) & visual assets
├── launch-kit/          # Launch campaign drafts (Show HN, Reddit, X, Awesome-lists)
├── CONTRIBUTING.md      # Contribution guidelines & PR hygiene
└── LICENSE              # Permissive MIT License
```

---

## 📄 License & Community

Apex Radar is open-source software licensed under the [MIT License](LICENSE).  
Created and maintained by [Alaa Roucadi](https://github.com/aroucadi). Contributions, bug reports, and new ATS connectors are welcome! Please check out [CONTRIBUTING.md](CONTRIBUTING.md) to get started.
