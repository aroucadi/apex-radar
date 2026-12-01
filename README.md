<div align="center">

# Apex Radar

<h4>Autonomous Mandate &amp; Contract Intelligence Engine: Direct ATS Ingestion, Deterministic B2B Gating, Multi-Factor Scoring, and 4-Part Strike Proposals</h4>

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square" alt="License: MIT" /></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-blue.svg?style=flat-square" alt="Python 3.11+" /></a>
  <a href="./tests/"><img src="https://img.shields.io/badge/CI%20Build-Passing%20(134%20Tests)-brightgreen.svg?style=flat-square" alt="CI Status" /></a>
  <a href="./.agents/skills/apex-radar/"><img src="https://img.shields.io/badge/NVIDIA%20SkillEvaluator-Grade%20A%20%C2%B7%20100%2F100-76B900.svg?style=flat-square" alt="NVIDIA SkillEvaluator" /></a>
  <a href="https://github.com/aroucadi/apex-radar/releases/latest"><img src="https://img.shields.io/badge/Release-v1.0.0-blue.svg?style=flat-square" alt="Release v1.0.0" /></a>
</p>

<p>
  <a href="#-30-second-quickstart">Quickstart</a> &middot;
  <a href="#-how-it-works">Architecture</a> &middot;
  <a href="#-flagship-agent-skill-nvidia-certified">Agent Skill</a> &middot;
  <a href="#-capabilities--trigger-to-output-matrix">Capabilities</a> &middot;
  <a href="#-3-ways-to-use-apex-radar">Usage Modes</a> &middot;
  <a href="#-benchmarking--differentiators">Differentiators</a> &middot;
  <a href="#-configuration--environment-variables">Configuration</a> &middot;
  <a href="#-governance--community">Governance</a>
</p>

</div>

---

<p align="center">
  <img src="assets/terminal-preview.svg" alt="Apex Radar Terminal &amp; Cockpit Preview" width="100%" />
</p>

---

> **Tired of sifting through thousands of lowball job listings and recruiter spam?**  
> **Apex Radar** is an autonomous, self-hosted engine that pulls high-paying contracts &amp; executive mandates (€700–€2,000/day | $10k–$30k/month) directly from enterprise ATS endpoints (Greenhouse, Lever, Ashby, Workable), matches them against your profile, and generates ready-to-send executive proposals in seconds.

---

## ⚡ 30-Second Quickstart

Launch the engine and local web cockpit in a single command with zero cloud dependencies:

### 1. One-Line Automated Installers
```bash
# macOS & Linux
curl -fsSL https://raw.githubusercontent.com/aroucadi/apex-radar/main/install.sh | bash

# Windows PowerShell
iwr -useb https://raw.githubusercontent.com/aroucadi/apex-radar/main/install.ps1 | iex
```

### 2. Manual Clone & Instant Launch
```bash
git clone https://github.com/aroucadi/apex-radar.git && cd apex-radar && python quickstart.py
```

`quickstart.py` automatically installs dependencies, initializes your local database, seeds demo mandates, and opens the Cockpit at **http://localhost:8080** in your default browser.

> [!TIP]
> **Zero API Keys Required for Local Operation**: Apex Radar includes a built-in heuristic and regex engine that normalizes rates, parses contracts, and filters noise **100% offline with zero external API keys**. Adding `GEMINI_API_KEY` in `.env` is entirely optional.

<details>
<summary><strong>Alternative deployment methods (Docker, pip / editable install)</strong></summary>

#### Docker Container
```bash
docker run -d -p 8080:8080 -e STORAGE_BACKEND=sqlite ghcr.io/aroucadi/apex-radar:latest
```

#### Python Virtualenv (Direct CLI)
```bash
python -m venv .venv
# Activate: source .venv/bin/activate (Linux/macOS) or .venv\Scripts\activate (Windows)
pip install -e .
apex scan --dry-run
```

</details>

---

## 💡 How It Works

```mermaid
flowchart LR
    A["📄 Candidate Profile<br/>(PDF or Text)"] --> D["🧠 Matcher & Dynamic Scorer"]
    B["🌐 14 Enterprise ATS Feeds<br/>(Greenhouse, Lever, Ashby)"] --> C["🛡️ B2B Rate Gater<br/>(Drops junior & low-pay)"]
    C --> D
    D --> E["📊 Interactive Web Cockpit<br/>(Sorted by Fit & Day Rate)"]
    E --> F["⚡ 4-Part Strike Proposal<br/>(Hooks, Levers, Terms, Questions)"]
```

---

## 🤖 Flagship Agent Skill (NVIDIA Certified)

Apex Radar includes an official, certified agent skill under [`.agents/skills/apex-radar`](.agents/skills/apex-radar/SKILL.md) conforming strictly to the **Open Agent Skills Standard** (`agentskills.io`).

Audited and verified by **NVIDIA SkillEvaluator** (`v1.3.1`) with static security scanning via **SkillSpector**, **Gitleaks**, and **Bandit**:

```text
╭─ NVIDIA SkillEvaluator · Tier 1 Validation Results ──────────────────────────────────────────╮
│  ✅ Schema & Repository Governance   11 of 11 checks passed                                 │
│  ✅ Security & Vulnerability Scan     SkillSpector Risk Score: 0 (Safe)                      │
│  ✅ Code Integrity & Secrets          Gitleaks + Bandit Clean                                │
│  ✅ AST Script Linting                0 Magic Numbers · Clean AST                            │
│  ✅ Harness Cross-Compatibility       Passed across 7 major agent harnesses                  │
│  ⭐ Overall Quality Score             Grade A · 100.0 / 100                                  │
╰─────────────────────────────────────────────────────────────────────── 12 of 12 Checks Passed ╯
```

### Agent Harness Compatibility Matrix
| Harness | Loading Status | Interaction Pattern |
| :--- | :--- | :--- |
| **Google Antigravity** | ✅ Native | Automated background scans, Telegram alerts, dynamic scoring |
| **Claude Code** | ✅ Supported | On-demand mandate extraction & proposal drafting via `.claude/skills` |
| **Codex** | ✅ Supported | Zero-dependency deterministic execution via `verify_opportunity.py` |
| **Hermes** | ✅ Supported | Instant discovery via trigger-first description formatting |
| **OpenClaw** | ✅ Supported | Sandboxed rate gating and ATS board ingestion |
| **OpenCode** | ✅ Supported | Direct skill caching and CLI execution |
| **Pi** | ✅ Supported | Project skill trust verification |

---

## 📋 Capabilities & Trigger-to-Output Matrix

| Trigger / User Intent | Command / Skill Prompt | Gating & Scoring Action | Deterministic Output |
| :--- | :--- | :--- | :--- |
| **Scan all ATS boards** | `apex scan` | Queries Greenhouse, Lever, Ashby, Workable APIs | Normalized leads stored in SQLite |
| **Inspect lead metrics** | `apex stats` | Computes portfolio distributions | Total leads, Tier A/B breakdown, average day rate |
| **Filter high-yield (€700+)** | `apex list --high-yield` | Applies `MIN_HIGH_YIELD_RATE_EUR` threshold | Scannable terminal table of qualified contracts |
| **Probe external job link** | `apex probe --url <url>` | Runs DOM-free content reduction (85% stripped) | Extracted rate, contract type, and client entity |
| **Draft Strike Proposal** | Cockpit UI / Skill | Executes 4-Part Strike Pack synthesis | Tailored InMail hook, rate justification, questions |

---

## 🚀 3 Ways to Use Apex Radar

<table><tbody><tr valign="top">
<td width="33%">

### 1. Web Cockpit
<p><b>Interactive Graphical UI</b></p>

Open **`http://localhost:8080`**:
- **Select Archetype**: Pre-set profiles (*AI Delivery Director, Fractional CISO, SOX Audit Lead*) or upload CV.
- **Filter Corridors**: Filter by daily rate (€, CHF, £) and Fit Score (0–100).
- **1-Click Strike Pack**: Generate customized InMail hooks, proposal copy, and attack questions.

</td>
<td width="33%">

### 2. URL Strike Probe (<kbd>P</kbd>)
<p><b>Instant On-Demand Extraction</b></p>

Found an external link?
- Press **<kbd>P</kbd>** in the Web Cockpit or run `apex probe --url <url>`.
- Cleans page with DOM-free content reduction (strips 85% HTML bloat).
- Extracts daily compensation &amp; contract status in sub-2 seconds.

</td>
<td width="33%">

### 3. Agent & Terminal CLI
<p><b>Automated Pipelines</b></p>

Automate your lead pipeline:
```bash
# Scan across ATS boards
apex scan --dry-run

# Show portfolio metrics
apex stats

# Probe unconfigured URL
apex probe --url "https://..."
```

</td>
</tr></tbody></table>

---

## 🎯 Benchmarking & Differentiators

| Traditional Scrapers & Job Boards | How Apex Radar Solves It |
| :--- | :--- |
| **Recruiter Spam & Reposts** | Pulls **directly** from enterprise public ATS JSON endpoints (`boards-api.greenhouse.io`, `api.lever.co`, `api.ashbyhq.com`), bypassing scrapers and middlemen. |
| **Hidden Compensation** | Automatically detects and normalizes currencies (€, CHF, £, $, AED), converting yearly salaries, hourly rates, and contractor TJMs to a standardized daily rate. |
| **Fragile Web Scrapers** | Uses **DOM-free content reduction**: strips HTML tags, scripts, and navbars, condensing pages by 85% before structured extraction. |
| **Generic Applications** | Automatically generates high-converting, 4-part executive proposals tailored to the specific role and company pain points. |
| **Cloud/Privacy Lock-in** | **100% local-first**: your resume and lead history stay in a local SQLite database (`data/radar.db`) on your machine. |

---

## ⚙️ Configuration & Environment Variables

Apex Radar works immediately with zero configuration out of the box. For customized thresholds or external dispatches, copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

<details>
<summary><strong>Environment Variables &amp; Threshold Reference</strong></summary>

| Variable | Required | Default | Description |
| :--- | :---: | :---: | :--- |
| `RADAR_DB_PATH` | No | `data/radar.db` | Path to local SQLite storage file |
| `MIN_HIGH_YIELD_RATE_EUR` | No | `700` | Minimum daily rate threshold for high-yield classification |
| `TIER_A_SCORE_THRESHOLD` | No | `85` | Match fit score threshold for Tier A contract status (0–100) |
| `TIER_B_SCORE_THRESHOLD` | No | `70` | Match fit score threshold for Tier B contract status (0–100) |
| `CACHE_DIR` | No | `data/cache` | Directory for cached ATS raw responses and payloads |
| `GEMINI_API_KEY` | No | — | Optional Google Gemini key for deep proposal reasoning |
| `TELEGRAM_BOT_TOKEN` | No | — | Optional bot token for automated Tier A contract alerts |
| `TELEGRAM_CHAT_ID` | No | — | Optional destination chat ID for contract notifications |

</details>

---

## 🔒 Privacy, Security & Token Transparency

- **Local Storage Architecture**: All resumes, extracted postings, and score logs reside strictly inside `data/radar.db` on your local filesystem. No telemetry or analytics are collected.
- **Zero Token Cost Default**: Baseline rate normalization, B2B gating, and heuristic scoring run 100% locally with zero LLM tokens and zero API costs.
- **Scandboxed Permissions**: The skill requests minimal scoped execution rights (`allowed-tools: "Bash(python3:*) Read"`) and makes outbound network calls solely to public ATS job board endpoints.

---

## ❓ Frequently Asked Questions (FAQ)

<details>
<summary><b>Is this tool only for AI jobs?</b></summary>

**No.** While the engine was originally inspired by AI engineering mandates, it classifies and scores roles across **all technical and leadership professions**:
- Software Engineering (Backend, Frontend, Fullstack, Cloud, Python, Java, Go, Rust)
- DevOps, Platform &amp; Kubernetes
- Cybersecurity, SecOps &amp; Fractional CISO
- Technical Delivery, Agile Coaching &amp; Program Management
- Finance, IT Audit &amp; SOX Compliance
- AI, Machine Learning &amp; Data Engineering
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

---

## 📜 Governance & Community

Apex Radar adheres to standard enterprise open-source repository governance:

- **[Contributing Guide](CONTRIBUTING.md)**: Development setup, test standards, and PR requirements.
- **[Code of Conduct](CODE_OF_CONDUCT.md)**: Contributor Covenant v2.1 community pledge.
- **[Security Policy](SECURITY.md)**: Vulnerability disclosure channels and local privacy architecture.
- **[Support & Help](SUPPORT.md)**: How to report bugs and suggest new ATS connectors.
- **[Changelog](CHANGELOG.md)**: Full release history and semantic version tracking.
- **[License](LICENSE)**: Released under the permissive **MIT License**.

---

<div align="center">

**Apex Radar** is free, open-source software released under the [MIT License](LICENSE).  
Built for independent consultants, fractional executives, and autonomous AI agents.

</div>
