<div align="center">

# Apex Radar ⚡

<h4>Autonomous Mandate & Contract Intelligence Engine: Direct ATS Ingestion, Deterministic B2B Gating, Multi-Factor Scoring, and 4-Part Strike Proposals</h4>

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.11 | 3.12 | 3.13](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![NVIDIA SkillEvaluator](https://img.shields.io/badge/NVIDIA%20SkillEvaluator-Grade%20A%20100%2F100-76B900.svg)](.agents/skills/apex-radar/)
[![Tests](https://img.shields.io/badge/Tests-134%20Passed-brightgreen.svg)](tests/)
[![Security: Clean](https://img.shields.io/badge/Security-0%20Issues%20%7C%20Safe-brightgreen.svg)](SECURITY.md)
[![Privacy: Local-First](https://img.shields.io/badge/Privacy-100%25%20Local%20SQLite-orange.svg)](src/storage/)
[![Stars](https://img.shields.io/github/stars/aroucadi/apex-radar?style=flat)](https://github.com/aroucadi/apex-radar/stargazers)
[![Forks](https://img.shields.io/github/forks/aroucadi/apex-radar?style=flat)](https://github.com/aroucadi/apex-radar/network/members)

<p align="center">
  <a href="#-30-second-quickstart">Get Started</a> •
  <a href="#-how-it-works">How It Works</a> •
  <a href="#-flagship-agent-skill-nvidia-certified">Flagship Agent Skill</a> •
  <a href="#-3-ways-to-use-apex-radar">3 Ways to Use</a> •
  <a href="#-benchmarking--differentiators">Differentiators</a> •
  <a href="#-frequently-asked-questions-faq">FAQ</a> •
  <a href="#-governance--community">Governance</a>
</p>

</div>

---

> **Tired of sifting through thousands of lowball job listings?**  
> **Apex Radar** is an autonomous, self-hosted engine that pulls high-paying contracts & executive mandates (€700–€2,000/day | $10k–$30k/month) directly from enterprise ATS endpoints (Greenhouse, Lever, Ashby), matches them against your resume, and generates ready-to-send executive proposals in seconds.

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

`quickstart.py` automatically installs dependencies, initializes your local database, seeds demo mandates, and opens the Cockpit at **http://localhost:8080** in your browser.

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

## 🤖 Flagship Agent Skill (NVIDIA Certified)

Apex Radar includes an official, certified agent skill under [`.agents/skills/apex-radar`](.agents/skills/apex-radar/SKILL.md) conforming strictly to the **Open Agent Skills Standard** (`agentskills.io`).

Audited by **NVIDIA SkillEvaluator** (`v1.3.1`) with static security scanning via **SkillSpector**, **Gitleaks**, and **Bandit**:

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

### Agent Harness Compatibility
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
- Extracts daily compensation & contract status in sub-2 seconds.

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

**Apex Radar** is crafted for elite independent consultants, fractional executives, and autonomous AI agents.  
⭐ **Star us on GitHub** if you find this tool valuable!

</div>
